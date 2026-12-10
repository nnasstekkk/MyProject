import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import crm_client

class FakeResponse:
    def __init__(self, data, status=200):
        self._data, self.status_code = data, status
    def raise_for_status(self):
        if self.status_code >= 400:
            raise Exception('HTTP error')
    def json(self):
        return self._data

def test_call_crm_method_success():
    with patch('crm_client.requests.post') as mock_post:
        mock_post.return_value = FakeResponse({'result': 42})
        res = crm_client.call_crm_method('http://x/rest/1/t/', 'crm.contact.add', {'fields': {}})
        assert res == {'result': 42}
        assert mock_post.call_args.args[0] == 'http://x/rest/1/t/crm.contact.add.json'

def test_call_crm_method_connection_error():
    with patch('crm_client.requests.post',
               side_effect=crm_client.requests.exceptions.ConnectionError('нет сети')):
        assert crm_client.call_crm_method('http://x/', 'crm.deal.add', {}) is None

def test_duplicate_check_finds_existing():
    with patch('crm_client.call_crm_method') as mock_call:
        mock_call.return_value = {'result': [{'ID': 5, 'NAME': 'Анна'}]}
        assert crm_client.find_contact_by_phone('http://x/', '+79001112233')['ID'] == 5

def test_duplicate_check_empty():
    with patch('crm_client.call_crm_method') as mock_call:
        mock_call.return_value = {'result': []}
        assert crm_client.find_contact_by_phone('http://x/', '+79009998877') is None

def test_deal_without_contact_duplicate():
    data = {'n': 2, 'm': 2, 'matrix': [[1, 2], [3, 4]]}
    with patch('crm_client.find_contact_by_phone', return_value={'ID': 7, 'NAME': 'A'}), \
         patch('crm_client.call_crm_method') as mock_call:
        mock_call.return_value = {'result': 101}
        crm_client.create_contact_and_deal('http://x/', {'name': 'A', 'last_name': 'B',
                                                         'phone': '+7'}, data)
        methods = [c.args[1] for c in mock_call.call_args_list]
        assert 'crm.contact.add' not in methods   # дубликат не создан
        assert 'crm.deal.add' in methods          # сделка создана