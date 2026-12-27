import datetime
from unittest import mock

import pytest

import google_services


def test_calendar_events_request_read_only_upcoming_events(tmp_path):
    start = "2030-05-10T10:00:00+02:00"
    request = mock.MagicMock()
    request.execute.return_value = {
        "items": [
            {"summary": "Planning", "start": {"dateTime": start}},
            {"summary": "Holiday", "start": {"date": "2030-05-11"}},
        ]
    }
    service = mock.MagicMock()
    service.events.return_value.list.return_value = request

    with mock.patch.object(google_services, "_service", return_value=service) as get_service, \
            mock.patch.object(google_services, "_execute", side_effect=lambda item: item.execute()):
        events = google_services.calendar_events(tmp_path)

    get_service.assert_called_once_with(
        tmp_path, "calendar", "v3", google_services.CALENDAR_SCOPE
    )
    service.events.return_value.list.assert_called_once()
    options = service.events.return_value.list.call_args.kwargs
    assert options["calendarId"] == "primary"
    assert options["maxResults"] == 5
    assert options["singleEvents"] is True
    assert options["orderBy"] == "startTime"
    assert options["timeMin"]
    expected_time = datetime.datetime.fromisoformat(start).astimezone().strftime("%A, %I:%M %p").lstrip("0")
    assert events == [("Planning", expected_time), ("Holiday", "Saturday, May 11")]


def test_unread_email_reads_only_sender_and_subject_metadata(tmp_path):
    request = mock.MagicMock()
    request.execute.side_effect = [
        {"messages": [{"id": "message-1"}]},
        {"payload": {"headers": [
            {"name": "From", "value": "sender@example.com"},
            {"name": "Subject", "value": "Meeting update"},
        ]}},
    ]
    service = mock.MagicMock()
    service.users.return_value.messages.return_value.list.return_value = request
    service.users.return_value.messages.return_value.get.return_value = request

    with mock.patch.object(google_services, "_service", return_value=service) as get_service, \
            mock.patch.object(google_services, "_execute", side_effect=lambda item: item.execute()):
        emails = google_services.unread_emails(tmp_path)

    get_service.assert_called_once_with(tmp_path, "gmail", "v1", google_services.GMAIL_SCOPE)
    service.users.return_value.messages.return_value.list.assert_called_once_with(
        userId="me", q="is:unread", maxResults=5
    )
    service.users.return_value.messages.return_value.get.assert_called_once_with(
        userId="me", id="message-1", format="metadata", metadataHeaders=["From", "Subject"]
    )
    assert emails == [("sender@example.com", "Meeting update")]


def test_google_access_requires_a_local_oauth_client_file(tmp_path, monkeypatch):
    monkeypatch.delenv("JARVIS_GOOGLE_CLIENT_SECRETS", raising=False)

    with pytest.raises(google_services.GoogleIntegrationError, match="JARVIS_GOOGLE_CLIENT_SECRETS"):
        google_services._service(tmp_path, "calendar", "v3", google_services.CALENDAR_SCOPE)
