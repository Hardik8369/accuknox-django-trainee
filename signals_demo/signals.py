"""
Django Signals — Accuknox Trainee Questions
============================================

Q1: Synchronous vs Asynchronous
Q2: Same thread as caller?
Q3: Same database transaction as caller?
"""

import threading
import time

from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import MyModel


# ---------------------------------------------------------------------------
# Q1 — Proof that signals run SYNCHRONOUSLY
# ---------------------------------------------------------------------------
# We record timestamps before/inside/after the signal. If the signal were
# async the "after" timestamp would be captured BEFORE "inside". Instead
# we always see:  before → inside → after  — proving synchronous execution.

Q1_LOG = []


@receiver(post_save, sender=MyModel, dispatch_uid="q1_sync_proof")
def q1_signal_handler(sender, instance, **kwargs):
    """Sleeps 1 s so the timing difference is unmistakable."""
    Q1_LOG.append(("inside_signal_start", time.time()))
    time.sleep(1)
    Q1_LOG.append(("inside_signal_end", time.time()))


# ---------------------------------------------------------------------------
# Q2 — Proof that signals run in the SAME THREAD as the caller
# ---------------------------------------------------------------------------

Q2_LOG = {}   # will hold  caller_thread_id  and  signal_thread_id


@receiver(post_save, sender=MyModel, dispatch_uid="q2_thread_proof")
def q2_signal_handler(sender, instance, **kwargs):
    Q2_LOG["signal_thread_id"] = threading.get_ident()


# ---------------------------------------------------------------------------
# Q3 — Proof that signals run in the SAME DB TRANSACTION as the caller
# ---------------------------------------------------------------------------
# Inside the signal we force a database error (rollback). If the signal
# shares the caller's transaction the whole save is also rolled back —
# meaning MyModel.objects.filter(name="tx_test").exists() returns False
# after the try/except block.

Q3_LOG = []


@receiver(post_save, sender=MyModel, dispatch_uid="q3_transaction_proof")
def q3_signal_handler(sender, instance, **kwargs):
    if instance.name != "tx_test":
        return
    Q3_LOG.append("signal_fired")
    # Deliberately blow up inside the signal to trigger a rollback
    raise Exception("Intentional error to prove shared transaction")
