from hide_my_email.capacity import CAP, count_label, should_warn, warning_message


def test_cap_is_750():
    assert CAP == 750


def test_count_label():
    assert count_label(272) == "272 / 750"


def test_no_warning_below_floor():
    assert should_warn(499, warn_floor=500, warn_step=50) is False


def test_warns_on_step_boundary_at_or_above_floor():
    assert should_warn(500, warn_floor=500, warn_step=50) is True
    assert should_warn(550, warn_floor=500, warn_step=50) is True
    assert should_warn(700, warn_floor=500, warn_step=50) is True


def test_no_warning_off_step_boundary():
    assert should_warn(551, warn_floor=500, warn_step=50) is False


def test_always_warns_in_final_stretch():
    assert should_warn(701, warn_floor=500, warn_step=50) is True
    assert should_warn(749, warn_floor=500, warn_step=50) is True


def test_warning_message_states_remaining_and_suggests_rm():
    msg = warning_message(700)
    assert "50" in msg
    assert "700 / 750" in msg
    assert "hme rm" in msg
