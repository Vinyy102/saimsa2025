from app.services.group_stage_service import GroupStageService

print("Testing group structure implementation with new rules:")

# Test the basic requirements
test_cases = [
    (1, "1 team -> 1 group"),
    (5, "5 teams -> 1 group"),
    (7, "7 teams -> 1 group"),
    (8, "8 teams -> 2 groups"),
    (12, "12 teams -> 2 groups"),
    (15, "15 teams -> 2 groups"),
    (16, "16 teams -> 4 groups"),
    (24, "24 teams -> 4 groups"),
    (32, "32 teams -> 4 groups"),
    (33, "33 teams -> 8 groups"),
    (64, "64 teams -> 8 groups")
]

for teams, description in test_cases:
    result = GroupStageService.calculate_group_structure(teams)
    print(f"{description}: {result[0]} groups {result[1]}")

# Test the maximum constraint of 8 teams per group
print("\nTesting maximum constraint:")
try:
    result = GroupStageService.calculate_group_structure(72)  # 8 groups of 9 teams each
    print("ERROR: Should have raised ValueError for more than 8 teams per group")
except ValueError as e:
    print("Correctly raised ValueError:", str(e))

# Test specific sports calling the method
print("\nTesting specific sports:")
soccer_result = GroupStageService._calculate_groups_for_soccer(20)
print("Soccer (20 teams):", soccer_result)

netball_result = GroupStageService._calculate_groups_for_netball(25)
print("Netball (25 teams):", netball_result)

snooker_result = GroupStageService._calculate_groups_for_snooker(30)
print("Snooker (30 teams):", snooker_result)