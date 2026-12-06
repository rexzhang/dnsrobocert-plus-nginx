import os
from dataclasses import MISSING, asdict, dataclass
from typing import Any, cast, overload

from dotenv import dotenv_values
from fabric import Connection, task
from invoke.context import Context

_DOCKER_PULL = "docker pull --platform=linux/amd64"
_DOCKER_BUILD = "docker buildx build --platform=linux/amd64 --build-arg BUILD_ENV=rex"  # TODO: t-string
_DOCKER_RUN = "docker run --platform=linux/amd64"
_c = Context()


class EnvValue:
    data: dict[str, str]

    def __init__(self, env_path: str = ".env") -> None:
        base_env = os.environ.copy()
        file_env = dotenv_values(env_path)
        self.data = {k: v for k, v in {**base_env, **file_env}.items() if v is not None}

    @overload
    def get(self, k: str) -> str | None: ...

    @overload
    def get(self, k: str, default: str) -> str: ...

    def get(self, k: str, default: Any = MISSING) -> str | None:
        value = self.data.get(k)
        if value is not None:
            return value

        if default is MISSING:
            return None

        if default is None:
            raise ValueError(f"The default value for key '{k}' cannot be None.")

        return cast(str, default)

    def __repr__(self) -> str:
        import json

        return json.dumps(self.data, indent=2)


def say_it(message: str) -> None:
    print(message)
    _c.run(f"say {message}")


@task
def env_prd(c: Context) -> None:
    DV.switch_to_prd()


@task
def docker_pull_base_image(c: Context) -> None:
    c.run(f"{_DOCKER_PULL} {DV.DOCKER_BASE_IMAGE_TAG}")
    print("pull docker base image finished.")


@task
def docker_push_image(c: Context) -> None:
    print("push docker image to register...")

    c.run(f"docker push {DV.DOCKER_IMAGE_FULL_NAME}")
    say_it("push finished.")


@task
def docker_pull_image(c: Context) -> None:
    c.run(f"{_DOCKER_PULL} {DV.DOCKER_IMAGE_FULL_NAME}")
    say_it("pull image finished.")


@task
def build(c: Context) -> None:
    docker_pull_base_image(c)
    docker_build(c)


@task
def docker_send_image(c: Context) -> None:
    print("send docker image to deploy server...")
    c.run(
        f'docker save {DV.DOCKER_IMAGE_FULL_NAME} | zstd -19 -c | ssh {DV.DEPLOY_SSH_USER}@{DV.DEPLOY_SSH_HOST} -p {DV.DEPLOY_SSH_PORT} "zstd -d -c | docker load"'
    )
    say_it("send image finished")


def _recreate_container(c: Context, container_name: str, docker_run_cmd: str) -> None:
    c.run(f"docker container stop {container_name}", warn=True)
    c.run(f"docker container rm {container_name}", warn=True)
    c.run(f"cd {DV.DEPLOY_WORK_PATH} && {docker_run_cmd}")

    say_it(f"deploy {container_name} finished")


def run_restart_script(c: Context) -> None:
    c.run(f"cd {DV.DEPLOY_WORK_PATH} && ./UpdateContainer.sh")


@dataclass
class DeployValue:
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)

        self._env_value = EnvValue()

    def _get_value_from_env(self, name: str, default: str | None = None) -> str:
        if default is None:
            value = self._env_value.get(
                f"{self.APP_NAME.replace("-", "_").upper()}_{self.DEPLOY_STAGE.upper()}_{name.upper()}"
            )
        else:
            value = self._env_value.get(
                f"{self.APP_NAME.replace("-", "_").upper()}_{self.DEPLOY_STAGE.upper()}_{name.upper()}",
                default,
            )

        if value is None:
            raise Exception(f"{name}, {default}")

        return value

    APP_NAME = "nginx-plush"

    # Target Host
    DEPLOY_STAGE = "dev"

    @property
    def DEPLOY_SSH_HOST(self) -> str:
        return self._get_value_from_env("DEPLOY_SSH_HOST")

    @property
    def DEPLOY_SSH_PORT(self) -> int:
        return int(self._get_value_from_env("DEPLOY_SSH_PORT"))

    @property
    def DEPLOY_SSH_USER(self) -> str:
        return self._get_value_from_env("DEPLOY_SSH_USER", "root")

    DEPLOY_WORK_PATH = f"~/apps/{APP_NAME}"

    # Docker Container Register
    CR_HOST_NAME = "cr.h.rexzhang.com"
    CR_NAME_SPACE = "rex"

    # Docker Image
    DOCKER_BASE_IMAGE_TAG = "python:3.15-alpine"

    @property
    def DOCKER_IMAGE_FULL_NAME(self) -> str:
        name = f"{self.CR_HOST_NAME}/{self.CR_NAME_SPACE}/{self.APP_NAME}"
        if self.DEPLOY_STAGE != "prd":
            name += f":{self.DEPLOY_STAGE}"

        return name

    # Docker Container
    def get_container_name(self, module: str) -> str:
        return f"{self.APP_NAME}-{self.DEPLOY_STAGE}-{module}"

    # Docker Container
    CONTAINER_GID = 1000
    CONTAINER_UID = 1000

    def asdict(self) -> dict[str, Any]:
        return asdict(self)

    def switch_to_prd(self) -> None:
        self.DEPLOY_STAGE = "prd"


DV = DeployValue()


@task()
def docker_build(c: Context) -> None:
    print("build docker image...")
    c.run(f"{_DOCKER_BUILD} -t {DV.DOCKER_IMAGE_FULL_NAME} .")

    say_it("docker image build finished")


@task
def deploy(c: Context) -> None:
    docker_push_image(c)

    conn = Connection(
        host=DV.DEPLOY_SSH_HOST, port=DV.DEPLOY_SSH_PORT, user=DV.DEPLOY_SSH_USER
    )
    docker_pull_image(conn)
    if DV.DEPLOY_STAGE == "dev":
        say_it("please run restart script")
    else:
        run_restart_script(conn)

    print("deploy finished")
    c.run(f"say docker deploy to {DV.DEPLOY_STAGE} finished")
