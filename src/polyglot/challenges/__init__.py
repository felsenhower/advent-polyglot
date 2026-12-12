from polyglot.challenges.base import Challenge
from polyglot.challenges.free import FreeChallenge
from polyglot.challenges.pool import PoolChallenge
from polyglot.challenges.random_ import RandomChallenge
from polyglot.config import Config

CHALLENGES: dict[str, type[Challenge]] = {
    "free": FreeChallenge,
    "random": RandomChallenge,
    "pool": PoolChallenge,
}


def get_challenge(config: Config) -> Challenge:
    return CHALLENGES[config.mode](config)
