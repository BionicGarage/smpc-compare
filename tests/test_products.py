"""Tests for reading the product from the command line."""

import sys

import pytest

from smpc_compare.products import read_product


def test_read_product_returns_known_product(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["cmd", "kesimpta"])
    assert read_product("evaluate", ["alecensa", "kesimpta"]) == "kesimpta"


def test_read_product_stops_without_product(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["cmd"])
    with pytest.raises(SystemExit):
        read_product("evaluate", ["alecensa", "kesimpta"])


def test_read_product_stops_on_typo(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["cmd", "kesimta"])
    with pytest.raises(SystemExit):
        read_product("evaluate", ["alecensa", "kesimpta"])
