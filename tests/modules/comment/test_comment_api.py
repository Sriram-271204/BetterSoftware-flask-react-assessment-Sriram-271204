from modules.authentication.types import AccessTokenErrorCode

from modules.comment.types import CommentErrorCode

from server import app

from tests.modules.comment.base_test_comment import BaseTestComment

class TestcommentApi (BaseTestComment):
    def test_create_comment_success(self)-> None:
        account, token= self.create_account_and_get_token()
        task =self.create_test_tesk(account_id=account.id)
        comment_data= {"content": self.DEFAULT_COMMENT_CONTENT}

        response =self.make_authenticated_comment_request("POST", account.id, token, task_id=task.id, data =comment_data)

        assert response.status_code== 201
        assert response.json is not None
        self.assert_comment_response(
            response.json, content=self.DEFAULT_COMMENT_CONTENT, task_id=task.id, account_id=account.id
        )
    def test_create_comment_missing_content(self)-> None:
        account, token= self.create_account_and_get_token()
        task =self.create_test_task(account_id=account.id)
        comment_data={}
        response =self.make_authenticated_comment_request("POST", account.id, token, task_id=task.id, data=comment_data)
        self.assert_error_response(response, 400, CommentErrorCode.BAD_REQUEST)
        assert "Content is required" in response.json.get("message")
    def test_create_comment_empty_content(self)-> None:
        account, token =self.create_account_and_get_token()
        task= self.create_test_task(account_id=account.id)
        comment_data={"content":""}
        response =self.make_authenticated_comment_request("POST", account.id, token, task_id=task.id, data=comment_data)
        self.assert_error_response(response, 400, CommentErrorCode.BAD_REQUEST) 
        assert "must be between 1 and 5000 characters" in response.json.get("message")
        
    def test_create_comment_whitespace_only_content(self)->None:
        account, token =self.create_account_and_get_token()
        task= self.create_test_task(account_id=account.id)
        comment_data= {"content":"  "}
        response= self.make_authenticated_comment_request("POST", account.id, token, task_id=task.id, data=comment_data)
        self.assert_error_response(response, 400, CommentErrorCode.BAD_REQUEST)
        
    def test_create_comment_exceeds_max_length(self) -> None:
        account, token =self.create_account_and_get_token()
        task= self.create_test_task(account_id=account.id)
        long_content="a"* 5001
        comment_data={"content": long_content}
        response= self.make_authenticated_comment_request("POST", account.id, token, task_id=task.id, data=comment_data)
        self.assert_error_response (response, 400, CommentErrorCode.BAD_REQUEST)

    def test_create_comment_no_auth(self) -> None:

        account,token = self.create_account_and_get_token()
        task= self.create_test_task(account_id=account.id)
        comment_data = {"content": self.DEFAULT_COMMENT_CONTENT}
        response = self.make_unauthenticated_comment_request("POST", account.id, task_id=task.id, data=comment_data)
        self.assert_error_response (response, 401, AccessTokenErrorCode.AUTHORIZATION_HEADER_NOT_FOUND)

    def test_get_all_comments_for_task_empty(self) -> None:

        account, token = self.create_account_and_get_token()
        task= self.create_test_task(account_id=account.id)
        response = self.make_authenticated_comment_request("GET", account.id, token, task_id=task.id)
        assert response.status_code == 200
        assert response.json is not None
        assert isinstance(response.json, list)
        assert len(response.json) == 0

    def test_get_all_comments_for_task_with_comments (self) -> None:
        
        account, token = self.create_account_and_get_token()
        task = self.create_test_task(account_id=account.id)
        self.create_multiple_test_comments(account_id=account.id, task_id=task.id, count=3)
        response = self.make_authenticated_comment_request("GET", account.id, token, task_id=task.id)
        assert response.status_code == 200
        assert isinstance(response.json, list)
        assert len (response.json) == 3
        assert response.json[0]["content"]== "Comment 3"
        assert response.json[1] ["content"] =="Comment 2"
        assert response.json [2] ["content"]== "Comment 1"

    def test_get_all_comments_for_task_no_auth(self) -> None: 
        account,_ = self.create_account_and_get_token()
        task=self.create_test_task(account_id=account.id)
        response = self.make_unauthenticated_comment_request("GET", account.id, task_id=task.id)
        self.assert_error_response(response, 401, AccessTokenErrorCode.AUTHORIZATION_HEADER_NOT_FOUND)

    def test_get_specific_comment_success(self) -> None:
        account, token= self.create_account_and_get_token()
        task= self.create_test_task(account_id=account.id)
        created_comment = self.create_test_comment(account_id=account.id, task_id=task.id, content="Test comment")
        response = self.make_authenticated_comment_request("GET", account.id, token, comment_id=created_comment.id)
        assert response.status_code == 200
        self.assert_comment_response(response.json, expected_comment=created_comment)

    def test_get_specific_comment_not_found(self) -> None:
        account, token = self.create_account_and_get_token()
        non_existent_comment_id= "507f1f77bcf86cd799439011"
        response = self.make_authenticated_comment_request("GET", account.id, token, comment_id=non_existent_comment_id)
        self.assert_error_response (response, 404, CommentErrorCode.NOT_FOUND)

    def test_get_specific_comment_no_auth(self) -> None:
        account,_= self.create_account_and_get_token() 
        fake_comment_id= "507f1f77bcf86cd799439011"
        response = self.make_unauthenticated_comment_request("GET", account.id, comment_id=fake_comment_id)
        self.assert_error_response(response, 401, AccessTokenErrorCode.AUTHORIZATION_HEADER_NOT_FOUND)

    def test_update_comment_success(self) -> None:
        account, token= self.create_account_and_get_token()
        task =self.create_test_task(account_id=account.id)
        created_comment = self.create_test_comment(account_id=account.id, task_id=task.id, content="Original content")
        update_data= {"content": "Updated content"}
        response = self.make_authenticated_comment_request(
            "PATCH", account.id, token, comment_id=created_comment.id, data=update_data
        )
        assert response.status_code== 200
        self.assert_comment_response(  
            response.json, id=created_comment.id, account_id=account.id, content="Updated content"
        )

    def test_update_comment_missing_content(self) -> None:
        account, token= self.create_account_and_get_token()
        task =self.create_test_task(account_id=account.id)
        created_comment = self.create_test_comment(account_id=account.id, task_id=task.id)
        update_data= {}
        response = self.make_authenticated_comment_request(
            "PATCH", account.id, token, comment_id=created_comment.id, data= update_data
        )
        self.assert_error_response(response, 400, CommentErrorCode.BAD_REQUEST)
        assert "Content is required" in response.json.get("message")

    def test_update_comment_empty_content(self) -> None:
        account, token = self.create_account_and_get_token()
        task= self.create_test_task(account_id=account.id)
        created_comment= self.create_test_comment(account_id=account.id, task_id=task.id)
        update_data= {"content": ""}
        response= self.make_authenticated_comment_request(
            "PATCH", account.id, token, comment_id=created_comment.id, data=update_data
        )
        self.assert_error_response(response, 400, CommentErrorCode. BAD_REQUEST)

    def test_update_comment_not_found(self) -> None:
        account, token = self.create_account_and_get_token()
        non_existent_comment_id = "507f1f77bcf86cd799439011"
        update_data= {"content": "Updated content"}
        response =self.make_authenticated_comment_request(
            "PATCH", account.id, token, comment_id=non_existent_comment_id, data=update_data
        )
        self.assert_error_response (response, 404, CommentErrorCode.NOT_FOUND)

    def test_update_comment_by_different_user(self) -> None:
        account1,_= self.create_account_and_get_token("user1@example.com", "password1")
        account2, token2 = self.create_account_and_get_token("user2@example.com", "password2")
        task = self.create_test_task(account_id=account1.id)
        comment = self.create_test_comment(account_id=account1.id, task_id=task.id) 
        update_data= {"content": "Trying to update someone else's comment"}
        response= self.make_authenticated_comment_request(
             "PATCH", account2.id, token2, comment_id=comment.id, data=update_data
         ) 
        self.assert_error_response(response, 404, CommentErrorCode. NOT_FOUND)

    def test_update_comment_no_auth(self) -> None:
        account,_ = self.create_account_and_get_token()
        fake_comment_id = "507f1f77bcf86cd799439011"
        update_data= {"content": "Updated content"}
        response= self.make_unauthenticated_comment_request("PATCH", account.id, comment_id=fake_comment_id, data=update_data)
        self.assert_error_response(response, 401, AccessTokenErrorCode.AUTHORIZATION_HEADER_NOT_FOUND)

    def test_delete_comment_success(self) -> None:
        account, token =self.create_account_and_get_token()
        task =self.create_test_task(account_id=account.id)
        created_comment = self.create_test_comment(account_id=account.id, task_id=task.id)
        delete_response = self.make_authenticated_comment_request("DELETE", account.id, token, comment_id=created_comment.id)
        assert delete_response.status_code== 204
        assert delete_response.data == b""
        get_response = self.make_authenticated_comment_request("GET", account.id, token, comment_id=created_comment.id)
        assert get_response.status_code== 404

    def test_delete_comment_not_found(self) -> None:
        account, token = self.create_account_and_get_token()
        non_existent_comment_id = "507f1f77bcf86cd799439011"
        response=self.make_authenticated_comment_request("DELETE", account.id, token,comment_id=non_existent_comment_id)
        self.assert_error_response(response,404,CommentErrorCode.NOT_FOUND)

    def test_delete_comment_by_different_user(self)->None:
        account2, token2 = self.create_account_and_get_token("user2@example.com", "password2")
        task= self.create_test_task(account_id=account2.id)
        comment= self.create_test_comment(account_id=account2.id, task_id=task.id)
        response = self.make_authenticated_comment_request("DELETE", account2.id, token2, comment_id=comment.id)
        self.assert_error_response (response, 404, CommentErrorCode.NOT_FOUND)
        get_response = self.make_authenticated_comment_request("GET", account2.id, token2, comment_id=comment.id)
        assert get_response.status_code == 404 

    def test_delete_comment_no_auth(self) -> None:
        account,_= self.create_account_and_get_token()
        fake_comment_id = "507f1f77bcf86cd799439011"
        response = self.make_unauthenticated_comment_request("DELETE", account.id, comment_id=fake_comment_id)
        self.assert_error_response(response, 401, AccessTokenErrorCode.AUTHORIZATION_HEADER_NOT_FOUND)

    def test_comments_isolated_by_task(self) -> None:
        account, token = self.create_account_and_get_token()
        task1= self.create_test_task(account_id=account.id, title="Task 1")
        task2= self.create_test_task(account_id=account.id, title="Task 2")
        comment1= self.create_test_comment(account_id=account.id, task_id=task1.id, content="Comment on task 1")
        comment2= self.create_test_comment(account_id=account.id, task_id=task2.id, content="Comment on task 2")
        response1= self.make_authenticated_comment_request("GET", account.id, token, task_id=task1.id) 
        assert response1.status_code== 200
        assert len(response1.json) ==1
        assert response1.json[0]["id"] == comment1.id

        response2 = self.make_authenticated_comment_request("GET", account.id, token, task_id=task2.id)
        assert response2.status_code==200
        assert len(response2.json) == 1
        assert response2.json[0]["id"] == comment2.id

    def test_invalid_json_request_body(self) -> None:
        account, token = self.create_account_and_get_token()
        task= self.create_test_task(account_id=account.id)
        invalid_json_data= "invalid json"
        with app.test_client() as client:
            response=client.post(
                self.get_comment_api_url(account.id, task.id),
                headers={**self.HEADERS, "Authorization": f"Bearer {token}"},
                data=invalid_json_data,
            )
        assert response.status_code== 400

    def test_content_trimming(self) -> None:
        account, token =self.create_account_and_get_token()
        task=self.create_test_task(account_id=account.id)
        comment_data = {"content": "Content with spaces"}
        response = self.make_authenticated_comment_request("POST", account.id, token, task_id=task.id, data=comment_data)
        assert response.status_code ==201
        assert response.json["content"]== "Content with spaces"

    def test_multiple_comments_ordering(self) -> None:
        """Test that comments are returned in reverse chronological order (most recent first)"""
        account, token = self.create_account_and_get_token()
        task= self.create_test_task(account_id=account.id)
        comment1 =self.create_test_comment(account_id=account.id, task_id=task.id, content= "First comment")
        comment2= self.create_test_comment(account_id=account.id, task_id=task.id, content="Second comment")
    def make_authenticated_comment_request(
        self, method, account_id, token, task_id=None, comment_id=None, data=None
    ):
        """Send authenticated request for comment APIs."""
        url = self.get_comment_api_url(account_id, task_id, comment_id)
        headers = {**self.HEADERS, "Authorization": f"Bearer {token}"}
        return self.client.open(url, method=method, headers=headers, json=data)

    def make_unauthenticated_comment_request(
        self, method, account_id, task_id=None, comment_id=None, data=None
    ):
        """Send unauthenticated request for comment APIs."""
        url = self.get_comment_api_url(account_id, task_id, comment_id)
        return self.client.open(url, method=method, headers=self.HEADERS, json=data)

    def get_comment_api_url(self, account_id, task_id=None, comment_id=None):
        """Helper to build any comment API URL."""
        if task_id is not None:
            return f"/accounts/{account_id}/tasks/{task_id}/comments"
        if comment_id is not None:
            return f"/accounts/{account_id}/comments/{comment_id}"
        raise ValueError("Either task_id or comment_id must be provided.")
