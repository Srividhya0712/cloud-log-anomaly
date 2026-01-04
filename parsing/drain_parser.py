"""
Drain3 Log Parser

This module provides log parsing functionality using the Drain3 algorithm
to extract log templates from raw log messages.
"""

from drain3 import TemplateMiner
from drain3.template_miner_config import TemplateMinerConfig

import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import DRAIN3_CONFIG


class DrainParser:
    """
    Drain3-based log parser for extracting templates from log messages.
    """
    
    def __init__(self, config_path=DRAIN3_CONFIG):
        """Initialize the Drain parser with configuration."""
        config = TemplateMinerConfig()
        config.load(config_path)
        self.template_miner = TemplateMiner(config=config)
    
    def parse(self, log_line):
        """
        Parse a single log line and extract its template.
        
        Args:
            log_line: Raw log string
            
        Returns:
            dict containing:
                - template_id: Unique ID of the log template
                - template: The extracted template pattern
                - parameters: Extracted variable parameters
        """
        result = self.template_miner.add_log_message(log_line)
        
        return {
            "template_id": result["cluster_id"],
            "template": result["template_mined"],
            "change_type": result["change_type"]  # 'none', 'cluster_created', 'cluster_template_changed'
        }
    
    def get_template_count(self):
        """Return the number of unique templates discovered."""
        return len(self.template_miner.drain.clusters)


# Singleton instance for reuse
_parser_instance = None

def get_parser():
    """Get or create a singleton parser instance."""
    global _parser_instance
    if _parser_instance is None:
        _parser_instance = DrainParser()
    return _parser_instance


if __name__ == "__main__":
    # Quick test
    parser = DrainParser()
    
    test_logs = [
        "081109 203518 148 INFO dfs.DataNode$DataXceiver: Receiving block blk_-1608999687919862906 src: /10.250.19.102:54106 dest: /10.250.19.102:50010",
        "081109 203518 149 INFO dfs.DataNode$DataXceiver: Receiving block blk_-1608999687919862907 src: /10.250.19.103:54107 dest: /10.250.19.103:50010",
        "081109 203519 150 INFO dfs.FSNamesystem: BLOCK* NameSystem.addStoredBlock: blockMap updated"
    ]
    
    print("Testing Drain Parser:")
    print("-" * 50)
    for log in test_logs:
        result = parser.parse(log)
        print(f"Template ID: {result['template_id']}")
        print(f"Template: {result['template']}")
        print(f"Change: {result['change_type']}")
        print("-" * 50)
    
    print(f"Total unique templates: {parser.get_template_count()}")
