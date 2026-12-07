import pytest
from validation import validate_description, EMPTY_DESCRIPTION, validate_priority, NOT_AN_INTEGER, OUT_OF_RANGE, validate_status, INVALID_STATUS, validate_search, EMPTY_SEARCH

@pytest.mark.parametrize('description', ["", "  ", "\n", "\t"])
def test_invalid_description(description):
    is_valid, cleaned_description, error_code = validate_description(description)
    assert not is_valid
    assert cleaned_description is None
    assert error_code == EMPTY_DESCRIPTION

@pytest.mark.parametrize('description, expected', 
[
    ('Wash the dishes', 'Wash the dishes'),
    ('  Clean the room  ', 'Clean the room'),
    ('\nDo homework\n', 'Do homework'),
    ('\tRead a book\t', 'Read a book'),
]
)

def test_valid_description(description, expected):
    is_valid, cleaned_description, error_code = validate_description(description)
    assert is_valid
    assert cleaned_description == expected
    assert error_code is None

@pytest.mark.parametrize('priority', ['a', '1.5', '!', ''])
def test_invalid_priority(priority):
    is_valid, numeric_value, error_code = validate_priority(priority)
    assert not is_valid
    assert numeric_value is None
    assert error_code == NOT_AN_INTEGER

@pytest.mark.parametrize('priority, expected', 
    [('0', 0),
     ('6', 6),
     ('69', 69),
     ('-1', -1),
     ('420', 420)])

def test_out_of_range_priority(priority, expected):
    is_valid, numeric_value, error_code = validate_priority(priority)
    assert not is_valid
    assert numeric_value == expected
    assert isinstance(numeric_value, int)
    assert error_code == OUT_OF_RANGE

@pytest.mark.parametrize('priority, expected',
    [('1', 1),
     ('3', 3),
     ('5', 5),
     (' 4 ', 4),
     ('+2', 2)])

def test_valid_priority(priority, expected):
    is_valid, numeric_value, error_code = validate_priority(priority)
    assert is_valid
    assert numeric_value == expected
    assert isinstance(numeric_value, int)
    assert error_code is None

@pytest.mark.parametrize('status, allow_completed, expected_validity, expected_value, expected_error',
    [
        ('not started', False, True, 'not started', None),
        ('in progress', False, True, 'in progress', None),
        ('completed', False, False, 'completed', INVALID_STATUS),
        ('completed', True, True, 'completed', None),
        ('invalid status', False, False, 'invalid status', INVALID_STATUS),
        ('  not started  ', False, True, 'not started', None),
        ('\ncompleted\n', True, True, 'completed', None),
    ]
)

def test_validate_status(status, allow_completed, expected_validity, expected_value, expected_error):
    is_valid, cleaned_status, error_code = validate_status(status, allow_completed)
    assert is_valid == expected_validity
    assert cleaned_status == expected_value
    assert error_code == expected_error

@pytest.mark.parametrize('search_term, expected_validity, expected_value, expected_error',
    [
        ('', False, None, EMPTY_SEARCH),
        ('   ', False, None, EMPTY_SEARCH),
        ('\n', False, None, EMPTY_SEARCH),
        ('\t', False, None, EMPTY_SEARCH),
        ('search term', True, 'search term', None),
        ('  another search  ', True, 'another search', None),
        ('SEARCH', True, 'SEARCH', None),
        ('  Mixed Case Search  ', True, 'Mixed Case Search', None)
    ]
)

def test_validate_search(search_term, expected_validity, expected_value, expected_error):
    is_valid, cleaned_search_term, error_code = validate_search(search_term)
    assert is_valid == expected_validity
    assert cleaned_search_term == expected_value
    assert error_code == expected_error