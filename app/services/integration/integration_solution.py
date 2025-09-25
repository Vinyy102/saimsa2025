#!/usr/bin/env python3
"""
Integration solution for fixing tournament progression to knockout brackets.
This demonstrates how to modify the existing system to ensure all tournaments
can progress smoothly to knockout brackets.
"""

def is_power_of_2(n):
    """Check if a number is a power of 2."""
    return n > 0 and (n & (n - 1)) == 0

def calculate_optimal_group_structure(total_teams):
    """
    Calculate the optimal group structure for smooth knockout progression.
    
    This function prioritizes:
    1. Creating power-of-2 qualified teams
    2. Balanced group sizes
    3. Reasonable number of groups
    
    Args:
        total_teams (int): Total number of teams
        
    Returns:
        tuple: (num_groups, group_sizes, qualified_teams)
    """
    if total_teams < 6:
        raise ValueError("Minimum 6 teams required for group stage tournament")
    
    # Try different approaches to find the best structure
    best_structure = None
    
    # Approach 1: Try to get exactly 8 qualified teams (optimal for many cases)
    for num_groups in range(2, min(10, total_teams // 2 + 1)):  # Limit to reasonable number of groups
        # Calculate group sizes
        base_size = total_teams // num_groups
        remainder = total_teams % num_groups
        group_sizes = [base_size + (1 if i < remainder else 0) for i in range(num_groups)]
        
        # Calculate qualified teams (2 per group)
        qualified_teams = num_groups * 2
        
        # Check if this gives us power of 2
        if is_power_of_2(qualified_teams):
            # Prefer 8 qualified teams, but accept any power of 2
            if qualified_teams == 8:
                return (num_groups, group_sizes, qualified_teams)
            elif best_structure is None:
                best_structure = (num_groups, group_sizes, qualified_teams)
    
    # If we found a power-of-2 structure, return it
    if best_structure is not None:
        return best_structure
    
    # Approach 2: Fall back to original algorithm but with better handling
    if total_teams % 4 == 0:
        num_groups = total_teams // 4
        group_sizes = [4] * num_groups
    elif total_teams % 3 == 0:
        num_groups = total_teams // 3
        group_sizes = [3] * num_groups
    else:
        # For other cases, find the optimal mix of 3s and 4s
        max_groups_of_4 = total_teams // 4
        remainder = total_teams % 4
        
        if remainder == 1:
            # Convert one group of 4 to a group of 3
            num_groups_of_4 = max_groups_of_4 - 1
            num_groups_of_3 = (total_teams - num_groups_of_4 * 4) // 3
            num_groups = num_groups_of_4 + num_groups_of_3
            group_sizes = [4] * num_groups_of_4 + [3] * num_groups_of_3
        elif remainder == 2:
            # Need to convert two groups of 4 to groups of 3
            if max_groups_of_4 >= 2:
                num_groups_of_4 = max_groups_of_4 - 2
                num_groups_of_3 = (total_teams - num_groups_of_4 * 4) // 3
                num_groups = num_groups_of_4 + num_groups_of_3
                group_sizes = [4] * num_groups_of_4 + [3] * num_groups_of_3
            else:
                # Not enough groups of 4 to convert, use all groups of 3
                num_groups = total_teams // 3
                group_sizes = [3] * num_groups
        else:  # remainder == 3
            num_groups_of_4 = max_groups_of_4
            num_groups_of_3 = 1
            num_groups = num_groups_of_4 + num_groups_of_3
            group_sizes = [4] * num_groups_of_4 + [3] * num_groups_of_3
    
    qualified_teams = num_groups * 2
    return (num_groups, group_sizes, qualified_teams)

def create_play_in_strategy(qualified_teams):
    """
    Create a strategy for handling non-power-of-2 qualified teams.
    
    Args:
        qualified_teams (int): Number of teams qualified from group stage
        
    Returns:
        dict: Strategy for handling these teams
    """
    if is_power_of_2(qualified_teams):
        return {
            "needs_play_in": False,
            "description": "Perfect power of 2 teams qualified",
            "main_bracket_teams": qualified_teams
        }
    
    # Calculate how to reduce to power of 2 using play-in matches
    # Find the largest power of 2 that is less than qualified_teams
    L = 1
    while L * 2 <= qualified_teams:
        L *= 2
    
    teams_to_eliminate = qualified_teams - L
    play_in_matches = teams_to_eliminate // 2
    
    return {
        "needs_play_in": True,
        "description": f"Need {play_in_matches} play-in matches to reduce {qualified_teams} teams to {L}",
        "play_in_matches": play_in_matches,
        "teams_in_play_in": teams_to_eliminate,
        "teams_with_byes": L - play_in_matches,
        "main_bracket_teams": L
    }

def demonstrate_complete_solution():
    """Demonstrate the complete solution for tournament progression."""
    print("COMPLETE SOLUTION: Tournament Progression to Knockout Brackets")
    print("=" * 65)
    
    test_cases = [
        {"teams": 6, "description": "Small tournament"},
        {"teams": 8, "description": "Perfect power of 2"},
        {"teams": 12, "description": "Problematic case (3 groups)"},
        {"teams": 16, "description": "Large tournament"},
        {"teams": 20, "description": "Problematic case (5 groups)"},
        {"teams": 24, "description": "Problematic case (6 groups)"},
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{i}. {test_case['description']}: {test_case['teams']} teams")
        print("-" * 50)
        
        try:
            # Calculate optimal group structure
            num_groups, group_sizes, qualified = calculate_optimal_group_structure(test_case['teams'])
            
            # Format group sizes for display
            size_counts = {}
            for size in group_sizes:
                size_counts[size] = size_counts.get(size, 0) + 1
            group_desc = ", ".join([f"{count}×{size}" for size, count in size_counts.items()])
            
            print(f"   Group Structure: {num_groups} groups ({group_desc})")
            print(f"   Qualified Teams: {qualified}")
            
            # Check if qualified teams form power of 2
            if is_power_of_2(qualified):
                print(f"   Knockout Ready: YES (Perfect power of 2)")
            else:
                print(f"   Knockout Ready: NO (Not power of 2)")
                
                # Create play-in strategy
                strategy = create_play_in_strategy(qualified)
                print(f"   Solution: {strategy['description']}")
                
                if strategy["needs_play_in"]:
                    print(f"     - Create {strategy['play_in_matches']} play-in matches")
                    print(f"     - {strategy['teams_in_play_in']} teams compete in play-in")
                    print(f"     - {strategy['teams_with_byes']} teams get byes")
                    print(f"     - {strategy['main_bracket_teams']} teams proceed to main bracket")
        
        except Exception as e:
            print(f"   ERROR: {str(e)}")

def show_implementation_plan():
    """Show how to implement the solution in the existing codebase."""
    print("\n\nIMPLEMENTATION PLAN")
    print("=" * 20)
    print("\n1. MODIFY GroupStageService.calculate_group_structure:")
    print("   Replace the existing algorithm with calculate_optimal_group_structure()")
    print("\n2. MODIFY TournamentService.generate_tournament_for_sport:")
    print("   After group stage creation, check if qualified teams form power of 2")
    print("   If not, automatically create play-in matches")
    print("\n3. ADD validation in UI:")
    print("   Warn users about tournament structures that may cause issues")
    print("   Suggest optimal structures based on number of teams")
    print("\n4. ENHANCE KnockoutService:")
    print("   Improve the play-in match creation to work seamlessly with")
    print("   group stage qualified teams")

if __name__ == "__main__":
    demonstrate_complete_solution()
    show_implementation_plan()