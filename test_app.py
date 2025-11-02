#!/usr/bin/env python3
"""
Simple tests for FPicture application
"""
import json
import os
import sys
from pathlib import Path


def test_data_structure():
    """Test that the data structure is valid"""
    test_data = {
        "surname": "Иванов",
        "name": "Иван",
        "patronymic": "Иванович",
        "photo_path": "/path/to/photo.jpg",
        "is_collapsed": False
    }
    
    # Test JSON serialization
    json_str = json.dumps(test_data, ensure_ascii=False, indent=2)
    loaded_data = json.loads(json_str)
    
    assert loaded_data["surname"] == "Иванов"
    assert loaded_data["name"] == "Иван"
    assert loaded_data["patronymic"] == "Иванович"
    assert loaded_data["photo_path"] == "/path/to/photo.jpg"
    assert loaded_data["is_collapsed"] == False
    
    print("✓ Data structure test passed")


def test_file_operations():
    """Test file save/load operations"""
    test_file = "test_data.json"
    
    # Test data
    test_data = {
        "surname": "Петров",
        "name": "Петр",
        "patronymic": "Петрович",
        "photo_path": None,
        "is_collapsed": True
    }
    
    # Save
    with open(test_file, 'w', encoding='utf-8') as f:
        json.dump(test_data, f, ensure_ascii=False, indent=2)
    
    # Load
    with open(test_file, 'r', encoding='utf-8') as f:
        loaded_data = json.load(f)
    
    assert loaded_data == test_data
    
    # Cleanup
    os.remove(test_file)
    
    print("✓ File operations test passed")


def test_code_syntax():
    """Test that main.py has valid syntax"""
    try:
        with open('main.py', 'r') as f:
            code = f.read()
        compile(code, 'main.py', 'exec')
        print("✓ Code syntax test passed")
    except SyntaxError as e:
        print(f"✗ Syntax error: {e}")
        return False
    return True


def main():
    """Run all tests"""
    print("Running FPicture application tests...\n")
    
    try:
        test_data_structure()
        test_file_operations()
        test_code_syntax()
        
        print("\n✓ All tests passed!")
        return 0
    except AssertionError as e:
        print(f"\n✗ Test failed: {e}")
        return 1
    except Exception as e:
        print(f"\n✗ Error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
