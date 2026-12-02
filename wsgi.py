import os
from pathlib import Path
from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "erp_project.settings")
application = get_wsgi_application()


def _bootstrap_vercel_sqlite():
    if not (os.environ.get("VERCEL") or os.environ.get("VERCEL_ENV")):
        return
    if os.environ.get("DATABASE_URL"):
        return
    db_path = Path("/tmp/db.sqlite3")
    ready_flag = Path("/tmp/.echo_db_ready")
    if ready_flag.exists() and db_path.exists() and db_path.stat().st_size > 0:
        return
    lock_path = Path("/tmp/.echo_db_init.lock")
    with open(lock_path, "w") as lock_f:
        try:
            import fcntl  # Linux / Vercel
            fcntl.flock(lock_f, fcntl.LOCK_EX)
        except ImportError:
            pass
        if not (ready_flag.exists() and db_path.exists() and db_path.stat().st_size > 0):
            from django.core.management import call_command

            call_command("migrate", interactive=False, verbosity=0)
            call_command("seed_erp", verbosity=0)
            ready_flag.write_text("ok")


try:
    _bootstrap_vercel_sqlite()
except Exception:
    pass

app = application
