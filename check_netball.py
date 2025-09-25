from app.services.tests.test_netball_40_plus import calculate_groups_for_four_groups_max_eight

try:
    result = calculate_groups_for_four_groups_max_eight(40)
    print("40 teams:", result)
except Exception as e:
    print("40 teams: ERROR -", e)

try:
    result = calculate_groups_for_four_groups_max_eight(32)
    print("32 teams:", result)
except Exception as e:
    print("32 teams: ERROR -", e)