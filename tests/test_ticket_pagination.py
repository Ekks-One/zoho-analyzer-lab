import zoho_api

from unittest.mock import Mock


def make_response(data=None, status_code=200):
    response = Mock(status_code=status_code)
    response.json.return_value = {"data": data}
    response.headers = {
        "X-Rate-Limit-Request-Weight-v3": "3"
    }
    return response


def test_ticket_pagination(monkeypatch):

    first_page = [
        {"id": str(i)}
        for i in range(100)
    ]

    second_page = [
        {"id": str(i)}
        for i in range(100, 200)
    ]

    third_page = [
        {"id": str(i)}
        for i in range(200, 250)
    ]

    mock_get = Mock(side_effect=[
        make_response(first_page),
        make_response(second_page),
        make_response(third_page)
    ])

    monkeypatch.setattr(
        zoho_api.requests, "get", mock_get
    )

    monkeypatch.setattr(
        zoho_api, "get_access_token",
        Mock(return_value="test_token")
    )

    tickets = zoho_api.get_tickets(limit=250)

    assert len(tickets) == 250
    assert tickets == first_page + second_page + third_page

    assert mock_get.call_count == 3

    offsets = [
        call.kwargs["params"]["from"]
        for call in mock_get.call_args_list
    ]

    limits = [
        call.kwargs["params"]["limit"]
        for call in mock_get.call_args_list
    ]

    assert offsets == [0, 100, 200]
    assert limits == [100, 100, 50]