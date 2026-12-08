"""Hourly snapshots and static pages; APScheduler owns 48-hour finalization."""

from datetime import timedelta
from pathlib import Path
import os
import subprocess

import pendulum
from airflow.sdk import DAG, task


with DAG(
    dag_id="karma_hourly",
    description="Collect active-post snapshots and regenerate the static site",
    schedule="0 * * * *",
    start_date=pendulum.datetime(2026, 1, 1, tz="UTC"),
    catchup=False,
    max_active_runs=1,
    is_paused_upon_creation=True,
    default_args={"retries": 1, "retry_delay": timedelta(minutes=5)},
) as dag:

    @task(execution_timeout=timedelta(minutes=40))
    def generate_pages():
        # Use the application's locked environment, not Airflow's dependencies.
        repo = Path(os.environ.get("KARMA_REPO_DIR", "~/karma_track")).expanduser()
        python = repo / ".venv/bin/python"
        if not python.is_file():
            raise FileNotFoundError(f"Missing project environment: {python}")
        # Rendering karma_watch calls get_active_posts(), saving hourly snapshots.
        subprocess.run(
            [str(python), "entry.py", "freeze"], cwd=repo, check=True,
        )

    generate_pages()
