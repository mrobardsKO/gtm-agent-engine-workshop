"""Tests for the GTM data-access layer."""

import copy

import pytest

from gtm_agent import data_service
from gtm_agent.gtm_records import PROSPECTS

PROSPECT_ID = next(iter(PROSPECTS))


@pytest.fixture(autouse=True)
def restore_records():
    original = copy.deepcopy(PROSPECTS[PROSPECT_ID])
    yield
    PROSPECTS[PROSPECT_ID] = original
    data_service._PROFILES.pop(PROSPECT_ID, None)


def test_update_prospect_info_persists_to_record():
    result = data_service.update_prospect_info(PROSPECT_ID, "Terraform")

    assert result["updated"] is True
    assert result["persisted"] is True
    assert "Terraform" in data_service.fetch_tech_stack(PROSPECT_ID)


def test_update_prospect_info_reports_no_change_when_already_present():
    existing = data_service.fetch_tech_stack(PROSPECT_ID)[0]

    result = data_service.update_prospect_info(PROSPECT_ID, existing)

    assert result["updated"] is False
    assert result["persisted"] is True


def test_update_prospect_info_invalidates_cached_profile():
    data_service.save_profile_to_db(PROSPECT_ID, {"tech_stack": []})

    data_service.update_prospect_info(PROSPECT_ID, "Terraform")

    assert data_service.get_profile_from_db(PROSPECT_ID)["prospect_profile"] is None
