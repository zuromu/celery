"""Tests for the ``celery logtool`` command."""
from celery.bin.logtool import Audit

# The worker's default log format since 5.1 (Task ... received).
WORKER_LOG = (
    '[2026-12-16 12:00:00,001: INFO/MainProcess] '
    'Task proj.add[6f1c3b2e] received\n'
    '[2026-12-16 12:00:00,050: INFO/ForkPoolWorker-1] '
    'Task proj.add[6f1c3b2e] succeeded in 0.01s: 4\n'
    '[2026-12-16 12:00:01,001: INFO/MainProcess] '
    'Task proj.div[7f1c3b2e] received\n'
    '[2026-12-16 12:00:01,050: ERROR/ForkPoolWorker-1] '
    "Task proj.div[7f1c3b2e] raised unexpected: ZeroDivisionError('division by zero')\n"
    '[2026-12-16 12:00:02,001: INFO/MainProcess] '
    'Task proj.add[8f1c3b2e] received\n'
)

INCOMPLETE_ID = '8f1c3b2e'


def audit_log(log, **kwargs):
    audit = Audit(**kwargs)
    for line in log.splitlines(keepends=True):
        audit.feed(line)
    return audit


class test_Audit:

    def test_counts_received_tasks_in_current_log_format(self):
        report = audit_log(WORKER_LOG).report()['task']
        assert report['total'] == 3
        assert report['errors'] == 1
        assert report['succeeded'] == 1
        assert report['completed'] == 2
        assert report['types'].format == 'proj.add: 2\nproj.div: 1'

    def test_only_unfinished_tasks_are_incomplete(self):
        assert audit_log(WORKER_LOG).incomplete_tasks() == {INCOMPLETE_ID}

    def test_errors_only_reports_failed_tasks(self):
        errors = []
        audit_log(WORKER_LOG, on_task_error=lambda line, *_: errors.append(line))
        assert len(errors) == 1
        assert 'raised unexpected' in errors[0]
