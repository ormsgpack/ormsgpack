import nox

nox.options.default_venv_backend = "uv"
nox.options.reuse_existing_virtualenvs = True

PYPROJECT = nox.project.load_toml("pyproject.toml")
PYTHON_VERSIONS = nox.project.python_versions(PYPROJECT, free_threaded=True)


@nox.session(venv_backend="none", default=False)
def python_versions(_session: nox.Session) -> None:
    print(" ".join(f"python{version}" for version in PYTHON_VERSIONS))


@nox.session(python="3.13")
def lint(session: nox.Session) -> None:
    session.run_install(
        "uv",
        "sync",
        "--frozen",
        "--no-install-project",
        "--group=lint",
        f"--python={session.virtualenv.location}",
        env={"UV_PROJECT_ENVIRONMENT": session.virtualenv.location},
    )
    session.run("ruff", "format", "--check", ".")
    session.run("ruff", "check", ".")
    session.run("tombi", "format", "--check")
    session.run("tombi", "lint")
    session.run("mypy", "python", "tests")
    session.run("cargo", "fmt", "--check", external=True)
    session.run("cargo", "clippy", "--", "-D", "warnings", external=True)


@nox.session(
    python=[
        *PYTHON_VERSIONS,
        "graalpy-3.11",
        "graalpy-3.12",
        "graalpy-3.13",
        "pypy-3.11",
    ]
)
def test(session: nox.Session) -> None:
    session.run_install(
        "uv",
        "sync",
        "--frozen",
        "--no-editable",
        f"--python={session.virtualenv.location}",
        env={"UV_PROJECT_ENVIRONMENT": session.virtualenv.location},
    )
    session.run("pytest")


@nox.session(python=PYTHON_VERSIONS, default=False, download_python="always")
def test_wheels(session: nox.Session) -> None:
    session.run_install(
        "uv",
        "sync",
        "--frozen",
        "--no-install-project",
        f"--python={session.virtualenv.location}",
        env={"UV_PROJECT_ENVIRONMENT": session.virtualenv.location},
    )
    session.install("--no-index", "--find-links=target/wheels", "ormsgpack")
    session.run("pytest")


@nox.session(python="3.13")
def docs(session: nox.Session) -> None:
    session.run_install(
        "uv",
        "sync",
        "--frozen",
        "--only-group=docs",
        f"--python={session.virtualenv.location}",
        env={"UV_PROJECT_ENVIRONMENT": session.virtualenv.location},
    )
    session.run("sphinx-build", "-b", "html", "-W", "docs", "docs/html")


@nox.session(python="3.13")
def check_leaks(session: nox.Session) -> None:
    session.run_install(
        "uv",
        "sync",
        "--frozen",
        "--no-editable",
        "--group=memray",
        "--config-settings-package=ormsgpack:build-args=-- --cfg check_leaks",
        f"--python={session.virtualenv.location}",
        env={"UV_PROJECT_ENVIRONMENT": session.virtualenv.location},
    )
    session.run("pytest", "--check-leaks")
