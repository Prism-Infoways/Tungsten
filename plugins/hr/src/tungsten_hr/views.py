"""Small HTML blocks the HR screens show: leave balance and this month's attendance."""

from __future__ import annotations

import datetime as dt
from typing import Any

from markupsafe import Markup, escape

from .models import Employee
from .service import ATTENDANCE_STATUSES, leave_balance, month_summary



def _num(value: float | None) -> str:
    return "∞" if value is None else f"{value:g}"


def balance_html(db: Any, employee: Employee | None, year: int | None = None) -> Markup:
    """One bar per leave type: used of allowed, and what is waiting for approval."""
    if employee is None or employee.id is None:
        return Markup("")
    rows = leave_balance(db, employee, year)
    if not rows:
        return Markup('<p class="text-sm text-gray-500 dark:text-gray-400">No leave types yet. Add them under HR, Leave types.</p>')
    out = ['<div class="grid gap-2.5" style="grid-template-columns:repeat(auto-fill,minmax(180px,1fr))">']
    for row in rows:
        allowed, used = row["allowed"], row["used"]
        width = min(100, round(used / allowed * 100)) if allowed else 0
        color = "#dc2626" if row["left"] is not None and row["left"] <= 0 else "#16a34a"
        waiting = (f'<div class="mt-0.5 text-xs text-warning-600 dark:text-warning-400">{_num(row["pending"])} waiting</div>'
                   if row["pending"] else "")
        out.append(
            f'<div class="tw-well p-3"><div class="text-xs text-gray-500 dark:text-gray-400">{escape(row["name"])}</div>'
            f'<div class="tw-figure mt-1 text-xl">{_num(row["left"])}'
            f' <span class="text-xs font-normal text-gray-500 dark:text-gray-400">left</span></div>'
            f'<span class="tw-track mt-1 mb-2"><span class="tw-track-bar" style="width:{width}%;background:{color}"></span></span>'
            f'<div class="text-xs text-gray-500 dark:text-gray-400">{_num(used)} used of {_num(allowed)}</div>{waiting}</div>')
    out.append("</div>")
    return Markup("".join(out))


def month_html(db: Any, employee: Employee | None, day: dt.date | None = None) -> Markup:
    """Counts of present, absent, leave... for the current month."""
    if employee is None or employee.id is None:
        return Markup("")
    day = day or dt.date.today()
    summary = month_summary(db, employee, day.year, day.month)
    cells = [(label, summary.get(key, 0)) for key, (label, _) in ATTENDANCE_STATUSES.items()]
    cells += [("Late", summary["late"]), ("Hours", summary["hours"])]
    out = [f'<div class="mb-2 text-xs text-gray-500 dark:text-gray-400">{day:%B %Y}</div>',
           '<div class="grid gap-2" style="grid-template-columns:repeat(auto-fill,minmax(110px,1fr))">']
    for label, value in cells:
        out.append(f'<div class="tw-well p-3"><div class="text-xs text-gray-500 dark:text-gray-400">{escape(label)}</div>'
                   f'<div class="tw-figure mt-1 text-lg">{value:g}</div></div>')
    out.append("</div>")
    return Markup("".join(out))
