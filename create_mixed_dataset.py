"""
Create Mixed Dataset - Combines BGL, HDFS, and Linux logs

This creates a heterogeneous dataset to demonstrate dynamic detector switching
across different log types.
"""

import os
import random

# Source files
DATASETS = [
    ("loghub-master/BGL/BGL_2k.log", "BGL"),      # Supercomputer logs
    ("loghub-master/HDFS/HDFS_2k.log", "HDFS"),   # Hadoop distributed file system
    ("loghub-master/Linux/Linux_2k.log", "Linux") # Linux system logs
]

OUTPUT_FILE = "loghub-master/mixed_logs.log"


def create_mixed_dataset(samples_per_dataset=500, shuffle=True):
    """
    Create a mixed dataset from multiple sources.
    
    Args:
        samples_per_dataset: Number of logs to sample from each dataset
        shuffle: Whether to shuffle the final dataset
    """
    all_logs = []
    
    print("=" * 60)
    print("Creating Mixed Dataset")
    print("=" * 60)
    
    for filepath, name in DATASETS:
        if not os.path.exists(filepath):
            print(f"[WARNING] {filepath} not found, skipping...")
            continue
        
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            lines = [line.strip() for line in f if line.strip()]
        
        # Sample logs
        sampled = lines[:samples_per_dataset] if len(lines) >= samples_per_dataset else lines
        
        print(f"[{name}] Sampled {len(sampled)} logs")
        all_logs.extend(sampled)
    
    # Shuffle for true mixing
    if shuffle:
        random.shuffle(all_logs)
        print(f"\n[MIXED] Shuffled {len(all_logs)} total logs")
    
    # Write output
    with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
        for log in all_logs:
            f.write(log + '\n')
    
    print(f"[OUTPUT] Saved to: {OUTPUT_FILE}")
    print("=" * 60)
    
    return len(all_logs)


if __name__ == "__main__":
    total = create_mixed_dataset(samples_per_dataset=500)
    print(f"\nTotal logs in mixed dataset: {total}")
    print("\nTo use this dataset, update config.py:")
    print('  ACTIVE_LOG_FILE = "loghub-master/mixed_logs.log"')
