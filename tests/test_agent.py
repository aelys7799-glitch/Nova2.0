"""Tests sans clé API : le modèle est remplacé par un modèle scripté."""

import asyncio

import pytest

from mistralai import agents

import revenus.main as coordinator
from revenus.specialists import (
    SPECIALISTS,
    content_strategist,
    freelance_hunter,
    market_watch,
    prospecting_scout,
)
from revenus.store import list_leads, list_opportunities, save_report


@pytest.fixture()
def scripted_agent():
    return coordinator.agent.override(
        model=agents.testing.ScriptedModel([agents.testing.reply("Réponse de test.")])
    )


def test_coordinator_declares_four_specialists():
    assert len(SPECIALISTS) == 4
    names = {specialist.name for specialist in SPECIALISTS}
    assert names == {
        "contenu-stratege",
        "prospection-scout",
        "veille-marche",
        "appels-offres-chasseur",
    }


def test_specialists_cannot_start_subagents():
    for specialist in SPECIALISTS:
        assert specialist.builtins.subagents is False


def test_store_tools_are_declared():
    assert {list_leads.name, list_opportunities.name, save_report.name} == {
        "list_leads",
        "list_opportunities",
        "save_report",
    }


def test_specialists_declare_their_tools():
    from revenus.web import web_fetch, web_search

    assert {tool.name for tool in market_watch.tools} == {
        "web_search",
        "web_fetch",
        "list_opportunities",
        "save_opportunity",
    }
    assert {tool.name for tool in freelance_hunter.tools} == {
        "web_search",
        "list_opportunities",
        "save_opportunity",
    }
    assert {tool.name for tool in prospecting_scout.tools} == {
        "web_search",
        "list_leads",
        "save_lead",
    }
    assert {tool.name for tool in content_strategist.tools} == {
        "web_search",
        "web_fetch",
        "save_report",
    }


def test_web_fetch_refuses_private_addresses():
    from revenus.web import _check_public_host

    with pytest.raises(Exception, match="privée"):
        _check_public_host("127.0.0.1")
    with pytest.raises(Exception, match="privée"):
        _check_public_host("169.254.169.254")


def test_daily_brief_prompt_contains_activity():
    prompt = coordinator.DAILY_BRIEF_PROMPT.format(activity="vente de cartes postales")
    assert "vente de cartes postales" in prompt


def test_scripted_run_returns_completed(scripted_agent):
    state = asyncio.run(scripted_agent.run("Bonjour"))
    assert isinstance(state, agents.Completed)
    assert state.text == "Réponse de test."
