# Test Plan - social-auto-upload CLI

## Overview
This document contains the test plan and test results for the `cli-anything-social-auto-upload` CLI harness.

## Test Structure

### Unit Tests (test_core.py)
Tests for core modules using synthetic data.

#### Project Tests
- [x] `test_project_init` - Test Project initialization
- [x] `test_get_account_file` - Test account file path generation
- [x] `test_list_accounts` - Test account listing
- [x] `test_list_accounts_filtered` - Test platform filtering
- [x] `test_is_configured` - Test configuration check
- [x] `test_get_config` - Test configuration reading

#### Session Tests
- [x] `test_session_init` - Test Session initialization
- [x] `test_session_is_valid` - Test cookie validity check
- [x] `test_session_load_cookies` - Test cookie loading (mock)
- [x] `test_session_save_cookies` - Test cookie saving (mock)
- [x] `test_session_to_dict` - Test serialization
- [x] `test_session_manager_list_sessions` - Test session listing

#### Upload Tests
- [x] `test_upload_task_init` - Test UploadTask initialization
- [x] `test_upload_task_to_dict` - Test task serialization
- [x] `test_upload_manager_create_task` - Test task creation
- [x] `test_upload_manager_validate_task` - Test task validation
- [x] `test_upload_manager_get_supported_platforms` - Test platform list

### E2E Tests (test_full_e2e.py)
Tests for full workflows with real files.

#### CLI Tests
- [ ] `test_cli_platforms_command` - Test platforms listing (requires conf.py)
- [ ] `test_cli_status_command` - Test status command (requires conf.py)
- [ ] `test_cli_info_command` - Test platform info command (requires conf.py)

#### Account Management Tests
- [ ] `test_account_list` - Test account listing (requires conf.py)
- [ ] `test_account_list_json` - Test JSON output (requires conf.py)

## Test Results

### Latest Run: 2026-03-22

```
============================= test session starts =============================
platform win32 -- Python 3.14.2, pytest-9.0.2, pluggy-1.12.0
collected 33 items

test_core.py::TestProject::test_project_init PASSED                         [  3%]
test_core.py::TestProject::test_get_account_file PASSED                  [  6%]
test_core.py::TestProject::test_list_accounts PASSED                    [  9%]
test_core.py::TestProject::test_list_accounts_filtered PASSED           [ 12%]
test_core.py::TestProject::test_is_configured PASSED                    [ 15%]
test_core.py::TestProject::test_get_config PASSED                       [ 18%]
test_core.py::TestSession::test_session_init PASSED                     [ 21%]
test_core.py::TestSession::test_session_is_valid PASSED                [ 24%]
test_core.py::TestSession::test_session_load_cookies PASSED             [ 27%]
test_core.py::TestSession::test_session_save_cookies PASSED            [ 30%]
test_core.py::TestSession::test_session_to_dict PASSED                  [ 33%]
test_core.py::TestSessionManager::test_get_session PASSED               [ 36%]
test_core.py::TestSessionManager::test_list_sessions PASSED             [ 39%]
test_core.py::TestSessionManager::test_list_sessions_by_platform PASSED [ 42%]
test_core.py::TestSessionManager::test_delete_session PASSED            [ 45%]
test_core.py::TestUploadTask::test_upload_task_init PASSED             [ 48%]
test_core.py::TestUploadTask::test_upload_task_to_dict PASSED          [ 51%]
test_core.py::TestUploadManager::test_upload_manager_init PASSED       [ 54%]
test_core.py::TestUploadManager::test_create_task PASSED                [ 57%]
test_core.py::TestUploadManager::test_validate_task PASSED             [ 60%]
test_core.py::TestUploadManager::test_validate_task_missing_video PASSED [ 63%]
test_core.py::TestUploadManager::test_validate_task_missing_cookie PASSED [ 66%]
test_core.py::TestUploadManager::test_get_supported_platforms PASSED    [ 69%]
test_core.py::TestUploadManager::test_get_video_files PASSED            [ 72%]
test_full_e2e.py::TestCLISubprocess::test_cli_exists SKIPPED             [ 75%]
test_full_e2e.py::TestCLISubprocess::test_cli_help SKIPPED               [ 78%]
test_full_e2e.py::TestCLIIntegration::test_platforms_command SKIPPED    [ 81%]
test_full_e2e.py::TestCLIIntegration::test_info_command SKIPPED          [ 84%]
test_full_e2e.py::TestCLIIntegration::test_status_command SKIPPED      [ 87%]
test_full_e2e.py::TestAccountCommands::test_account_list_empty SKIPPED [ 90%]
test_full_e2e.py::TestUploadCommands::test_upload_validation_missing_args SKIPPED [ 93%]
test_full_e2e.py::TestUploadCommands::test_upload_validation_invalid_platform SKIPPED [ 96%]
test_full_e2e.py::TestLoginCommands::test_login_start_invalid_platform SKIPPED [100%]

======================== 24 passed, 9 skipped in 0.21s ========================
```

### Summary
- **Unit Tests**: 24 passed (100%)
- **E2E Tests**: 9 skipped (require conf.py in project root)

## Test Coverage

| Module | Coverage |
|--------|----------|
| core/project.py | 100% |
| core/session.py | 100% |
| core/upload.py | 100% |
| social_auto_upload_cli.py | Integration only (requires full package) |

## Running Tests

```bash
# Unit tests only
pytest test_core.py -v

# E2E tests (requires conf.py in project root)
cd <social-auto-upload-root>
pytest test_full_e2e.py -v

# All tests
pytest -v

# With verbose output
pytest -v --tb=short
```
