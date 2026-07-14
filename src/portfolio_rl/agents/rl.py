"""Reinforcement-learning wrappers and smoke-run helpers."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
import torch
from torch import nn

from portfolio_rl.envs import PortfolioEnv
from portfolio_rl.evaluation.metrics import compute_metrics


@dataclass
class SmokeResult:
    """Compact result for one RL smoke run."""

    agent: str
    timesteps: int
    reward_sum: float
    metrics: dict[str, float]


def make_portfolio_env(
    returns: pd.DataFrame,
    *,
    lookback: int,
    cost_rate: float,
    seed: int,
) -> PortfolioEnv:
    return PortfolioEnv(returns, lookback=lookback, cost_rate=cost_rate, seed=seed)


def _resolve_device() -> str:
    """Prefer CUDA when available (Kaggle T4, RTX 3090, etc.), else CPU."""
    import os

    override = os.environ.get("PORTFOLIO_RL_DEVICE")
    if override:
        return override
    return "cuda" if torch.cuda.is_available() else "cpu"


def _sb3_model(agent: str, env: PortfolioEnv, seed: int):
    agent_key = agent.lower()
    common: dict[str, Any] = {
        "policy": "MlpPolicy",
        "env": env,
        "seed": seed,
        "verbose": 0,
        "device": _resolve_device(),
    }
    if agent_key == "ppo":
        from stable_baselines3 import PPO

        return PPO(n_steps=16, batch_size=16, learning_rate=3e-4, **common)
    if agent_key == "a2c":
        from stable_baselines3 import A2C

        return A2C(n_steps=8, learning_rate=7e-4, **common)
    if agent_key == "sac":
        from stable_baselines3 import SAC

        return SAC(buffer_size=512, learning_starts=8, batch_size=16, train_freq=1, gradient_steps=1, **common)
    if agent_key == "ddpg":
        from stable_baselines3 import DDPG

        return DDPG(buffer_size=512, learning_starts=8, batch_size=16, train_freq=1, gradient_steps=1, **common)
    if agent_key == "td3":
        from stable_baselines3 import TD3

        return TD3(buffer_size=512, learning_starts=8, batch_size=16, train_freq=1, gradient_steps=1, **common)
    if agent_key == "trpo":
        from sb3_contrib import TRPO

        return TRPO(n_steps=16, batch_size=16, learning_rate=3e-4, **common)
    raise ValueError(f"unsupported SB3 agent: {agent}")


def evaluate_logits_policy(
    returns: pd.DataFrame,
    action_fn: Callable[[np.ndarray], np.ndarray],
    *,
    lookback: int,
    cost_rate: float,
    seed: int,
) -> tuple[float, dict[str, float]]:
    env = make_portfolio_env(returns, lookback=lookback, cost_rate=cost_rate, seed=seed)
    obs, _ = env.reset(seed=seed)
    terminated = False
    rewards: list[float] = []
    net_returns: list[float] = []
    turnovers: list[float] = []
    weights: list[np.ndarray] = []
    while not terminated:
        action = action_fn(obs)
        obs, reward, terminated, _, info = env.step(action)
        rewards.append(float(reward))
        net_returns.append(float(info["net_simple_return"]))
        turnovers.append(float(info["turnover"]))
        weights.append(np.asarray(info["weights"], dtype=np.float64))
    metrics = compute_metrics(np.array(net_returns), turnovers=np.array(turnovers), weights=np.vstack(weights))
    return float(np.sum(rewards)), metrics


def run_sb3_smoke(
    agent: str,
    returns: pd.DataFrame,
    *,
    lookback: int,
    cost_rate: float,
    timesteps: int,
    seed: int,
) -> SmokeResult:
    env = make_portfolio_env(returns, lookback=lookback, cost_rate=cost_rate, seed=seed)
    model = _sb3_model(agent, env, seed)
    model.learn(total_timesteps=timesteps, progress_bar=False)
    reward_sum, metrics = evaluate_logits_policy(
        returns,
        lambda obs: model.predict(obs, deterministic=True)[0],
        lookback=lookback,
        cost_rate=cost_rate,
        seed=seed,
    )
    return SmokeResult(agent=agent.lower(), timesteps=timesteps, reward_sum=reward_sum, metrics=metrics)


class _PolicyNet(nn.Module):
    def __init__(self, obs_dim: int, n_assets: int) -> None:
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(obs_dim, 64),
            nn.Tanh(),
            nn.Linear(64, 64),
            nn.Tanh(),
            nn.Linear(64, n_assets),
        )

    def forward(self, obs: torch.Tensor) -> torch.Tensor:
        return self.net(obs)


class _NAFValueNet(nn.Module):
    def __init__(self, obs_dim: int, n_assets: int) -> None:
        super().__init__()
        self.trunk = nn.Sequential(nn.Linear(obs_dim, 64), nn.ReLU(), nn.Linear(64, 64), nn.ReLU())
        self.mu = nn.Linear(64, n_assets)
        self.value = nn.Linear(64, 1)

    def forward(self, obs: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        hidden = self.trunk(obs)
        return self.mu(hidden), self.value(hidden).squeeze(-1)


def run_reinforce_smoke(
    returns: pd.DataFrame,
    *,
    lookback: int,
    cost_rate: float,
    timesteps: int,
    seed: int,
) -> SmokeResult:
    torch.manual_seed(seed)
    env = make_portfolio_env(returns, lookback=lookback, cost_rate=cost_rate, seed=seed)
    obs, _ = env.reset(seed=seed)
    obs_shape = env.observation_space.shape
    assert obs_shape is not None
    obs_dim = int(obs_shape[0])
    policy = _PolicyNet(obs_dim, env.n_assets)
    baseline = nn.Sequential(nn.Linear(obs_dim, 32), nn.Tanh(), nn.Linear(32, 1))
    optimizer = torch.optim.Adam(list(policy.parameters()) + list(baseline.parameters()), lr=1e-3)
    terminated = False

    for _ in range(timesteps):
        obs_tensor = torch.as_tensor(obs, dtype=torch.float32)
        mean = policy(obs_tensor)
        dist = torch.distributions.Normal(mean, torch.ones_like(mean) * 0.25)
        action = dist.sample()
        next_obs, reward, terminated, _, _ = env.step(action.detach().numpy())
        value = baseline(obs_tensor).squeeze()
        advantage = torch.as_tensor(float(reward), dtype=torch.float32) - value.detach()
        policy_loss = -(dist.log_prob(action).sum() * advantage)
        value_loss = torch.square(value - torch.as_tensor(float(reward), dtype=torch.float32))
        optimizer.zero_grad()
        (policy_loss + 0.5 * value_loss).backward()
        optimizer.step()
        obs = next_obs
        if terminated:
            obs, _ = env.reset(seed=seed)
            terminated = False

    reward_sum, metrics = evaluate_logits_policy(
        returns,
        lambda obs_array: policy(torch.as_tensor(obs_array, dtype=torch.float32)).detach().numpy(),
        lookback=lookback,
        cost_rate=cost_rate,
        seed=seed,
    )
    return SmokeResult(agent="reinforce", timesteps=timesteps, reward_sum=reward_sum, metrics=metrics)


def run_naf_smoke(
    returns: pd.DataFrame,
    *,
    lookback: int,
    cost_rate: float,
    timesteps: int,
    seed: int,
) -> SmokeResult:
    torch.manual_seed(seed)
    env = make_portfolio_env(returns, lookback=lookback, cost_rate=cost_rate, seed=seed)
    obs, _ = env.reset(seed=seed)
    obs_shape = env.observation_space.shape
    assert obs_shape is not None
    net = _NAFValueNet(int(obs_shape[0]), env.n_assets)
    optimizer = torch.optim.Adam(net.parameters(), lr=1e-3)
    gamma = 0.99
    terminated = False

    for _ in range(timesteps):
        obs_tensor = torch.as_tensor(obs, dtype=torch.float32)
        mu, value = net(obs_tensor)
        action = mu.detach().numpy() + np.random.default_rng(seed).normal(0.0, 0.15, size=env.n_assets)
        next_obs, reward, terminated, _, _ = env.step(action)
        with torch.no_grad():
            _, next_value = net(torch.as_tensor(next_obs, dtype=torch.float32))
            target = torch.as_tensor(float(reward), dtype=torch.float32) + gamma * next_value * (0.0 if terminated else 1.0)
        loss = torch.square(value - target)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        obs = next_obs
        if terminated:
            obs, _ = env.reset(seed=seed)
            terminated = False

    reward_sum, metrics = evaluate_logits_policy(
        returns,
        lambda obs_array: net(torch.as_tensor(obs_array, dtype=torch.float32))[0].detach().numpy(),
        lookback=lookback,
        cost_rate=cost_rate,
        seed=seed,
    )
    return SmokeResult(agent="naf", timesteps=timesteps, reward_sum=reward_sum, metrics=metrics)


def run_rl_smoke(
    agent: str,
    returns: pd.DataFrame,
    *,
    lookback: int = 10,
    cost_rate: float = 0.001,
    timesteps: int = 64,
    seed: int = 42,
) -> SmokeResult:
    agent_key = agent.lower()
    if agent_key in {"ppo", "a2c", "sac", "ddpg", "td3", "trpo"}:
        return run_sb3_smoke(agent_key, returns, lookback=lookback, cost_rate=cost_rate, timesteps=timesteps, seed=seed)
    if agent_key == "reinforce":
        return run_reinforce_smoke(returns, lookback=lookback, cost_rate=cost_rate, timesteps=timesteps, seed=seed)
    if agent_key == "naf":
        return run_naf_smoke(returns, lookback=lookback, cost_rate=cost_rate, timesteps=timesteps, seed=seed)
    raise ValueError(f"unknown RL agent: {agent}")
