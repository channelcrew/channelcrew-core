import pytest

from channelcrew_core.config import load_config, resolve
from channelcrew_core.db import DB


@pytest.fixture
def cfg(tmp_path):
    return load_config(tmp_path)


@pytest.fixture
def db(cfg):
    with DB(resolve(cfg, cfg["paths"]["db"])) as database:
        yield database
