from los_checker import check_los_conditions  # Import the function we created

def test_los_conditions():
    # Test different UAV positions
    test_positions = [
        [600, 600, 1000],    # Position 1: Middle of the area, low altitude
        [500, 500, 1000],   # Position 2: Middle of the area, high altitude
        [0, 0, 500],        # Position 3: Corner position
        [14.2, 33.7, 47.4],  # Position 4: Another corner
    ]
    
    # Test each position
    for i, uav_pos in enumerate(test_positions, 1):
        print(f"\nTest {i}: UAV Position = {uav_pos}")
        try:
            # Get LoS results for this position
            results = check_los_conditions("Input.json", uav_pos)
            
            # Print results
            print("\nLoS conditions for each UE:")
            print("-" * 30)
            for ue_id, has_los in results.items():
                status = "LoS" if has_los else "NLoS"
                print(f"UE {ue_id}: {status}")
                
            # Calculate statistics
            total_ues = len(results)
            los_count = sum(1 for has_los in results.values() if has_los)
            nlos_count = total_ues - los_count
            
            print(f"\nSummary:")
            print(f"Total UEs: {total_ues}")
            print(f"LoS connections: {los_count}")
            print(f"NLoS connections: {nlos_count}")
            print(f"LoS percentage: {(los_count/total_ues)*100:.1f}%")
            
        except Exception as e:
            print(f"Error processing UAV position {uav_pos}: {str(e)}")

if __name__ == "__main__":
    print("Starting LoS/NLoS Test...")
    test_los_conditions()
    print("\nTest completed!")