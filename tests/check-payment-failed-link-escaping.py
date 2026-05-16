#!/usr/bin/env python3
"""Guard payment-failed admin links against raw label rendering."""

import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text()


def assert_link_label_encoded(source, expression, path):
    safe = re.compile(
        r"Html::a\s*\(\s*Html::encode\s*\(\s*" + re.escape(expression) + r"\s*\)",
        re.S,
    )
    unsafe = re.compile(r"Html::a\s*\(\s*" + re.escape(expression) + r"\s*,", re.S)

    if unsafe.search(source):
        raise AssertionError(f"{path} renders {expression} as raw link text")
    if not safe.search(source):
        raise AssertionError(f"{path} does not encode {expression} link text")


index = read("backend/views/payment-failed/index.php")
view = read("backend/views/payment-failed/view.php")

for expression in ("$model->payment_uuid", "$model->order_uuid"):
    assert_link_label_encoded(index, expression, "backend/views/payment-failed/index.php")
    assert_link_label_encoded(view, expression, "backend/views/payment-failed/view.php")

assert_link_label_encoded(
    view,
    "$model->restaurant->name",
    "backend/views/payment-failed/view.php",
)

print("Payment-failed link label escaping guard passed.")
