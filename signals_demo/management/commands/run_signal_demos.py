"""
management/commands/run_signal_demos.py

Run with:
    python manage.py run_signal_demos
"""

import threading
import time

from django.core.management.base import BaseCommand
from django.db import transaction

from signals_demo.models import MyModel
from signals_demo.signals import Q1_LOG, Q2_LOG, Q3_LOG


class Command(BaseCommand):
    help = "Demonstrate Django signal behaviour (Q1, Q2, Q3)"

    # ------------------------------------------------------------------
    def handle(self, *args, **options):
        self._demo_q1()
        self._demo_q2()
        self._demo_q3()

    # ------------------------------------------------------------------
    # Q1 — Synchronous execution
    # ------------------------------------------------------------------
    def _demo_q1(self):
        self.stdout.write(self.style.MIGRATE_HEADING("\n=== Q1: Synchronous vs Asynchronous ==="))

        Q1_LOG.clear()
        Q1_LOG.append(("before_save", time.time()))

        MyModel.objects.create(name="sync_test")          # triggers signal

        Q1_LOG.append(("after_save", time.time()))

        before   = Q1_LOG[0][1]
        sig_start = Q1_LOG[1][1]
        sig_end  = Q1_LOG[2][1]
        after    = Q1_LOG[3][1]

        self.stdout.write(
            f"  before_save      : t=0.000 s\n"
            f"  signal_start     : t={sig_start - before:.3f} s\n"
            f"  signal_end       : t={sig_end   - before:.3f} s  (signal slept 1 s)\n"
            f"  after_save       : t={after     - before:.3f} s\n"
        )

        if after >= sig_end:
            self.stdout.write(self.style.SUCCESS(
                "  ✔ SYNCHRONOUS — 'after_save' is captured only AFTER the signal\n"
                "    completes. The caller was BLOCKED for the signal's 1-second sleep."
            ))
        else:
            self.stdout.write(self.style.ERROR("  ✘ Unexpected ordering!"))

    # ------------------------------------------------------------------
    # Q2 — Same thread
    # ------------------------------------------------------------------
    def _demo_q2(self):
        self.stdout.write(self.style.MIGRATE_HEADING("\n=== Q2: Same Thread as Caller? ==="))

        Q2_LOG.clear()
        caller_thread_id = threading.get_ident()

        MyModel.objects.create(name="thread_test")        # triggers signal

        signal_thread_id = Q2_LOG.get("signal_thread_id")

        self.stdout.write(
            f"  Caller thread id : {caller_thread_id}\n"
            f"  Signal thread id : {signal_thread_id}\n"
        )

        if caller_thread_id == signal_thread_id:
            self.stdout.write(self.style.SUCCESS(
                "  ✔ SAME THREAD — Both IDs are identical. Django fires the signal\n"
                "    on the same OS thread that called .save() / .create()."
            ))
        else:
            self.stdout.write(self.style.ERROR("  ✘ Different threads — unexpected!"))

    # ------------------------------------------------------------------
    # Q3 — Same database transaction
    # ------------------------------------------------------------------
    def _demo_q3(self):
        self.stdout.write(self.style.MIGRATE_HEADING("\n=== Q3: Same Database Transaction as Caller? ==="))

        Q3_LOG.clear()
        created = False

        try:
            with transaction.atomic():
                # The signal for this save will raise an exception,
                # which bubbles up here and causes atomic() to ROLLBACK.
                MyModel.objects.create(name="tx_test")
                created = True   # never reached if signal raises
        except Exception as exc:
            self.stdout.write(f"  Exception caught : {exc}")

        # If the signal shares the transaction, the row is rolled back too.
        exists = MyModel.objects.filter(name="tx_test").exists()

        self.stdout.write(
            f"  Signal fired     : {'tx_test' in str(Q3_LOG)}\n"
            f"  Row in DB after  : {exists}\n"
        )

        if not exists:
            self.stdout.write(self.style.SUCCESS(
                "  ✔ SAME TRANSACTION — The signal's exception rolled back the\n"
                "    entire atomic block, so the row does NOT exist in the DB.\n"
                "    The signal runs inside the caller's transaction."
            ))
        else:
            self.stdout.write(self.style.ERROR(
                "  ✘ Row persisted — signal ran in a separate transaction."
            ))
