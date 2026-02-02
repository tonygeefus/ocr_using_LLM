"""
Webhook notification service.
"""
import json
import requests
from typing import Dict, Any, Optional
from datetime import datetime
from src.models.schemas import WebhookPayload


class WebhookService:
    """Service for sending webhook notifications."""
    
    @staticmethod
    def send_webhook(webhook_url: str, payload: WebhookPayload, max_retries: int = 3) -> bool:
        """
        Send webhook notification with retry logic.
        
        Args:
            webhook_url: The webhook URL to send to
            payload: The webhook payload
            max_retries: Maximum number of retry attempts
            
        Returns:
            bool: True if webhook was sent successfully, False otherwise
        """
        headers = {
            'Content-Type': 'application/json',
            'User-Agent': 'OCR-Document-Processing-System/2.0'
        }
        
        payload_dict = payload.dict()
        
        for attempt in range(max_retries + 1):
            try:
                print(f"Sending webhook to {webhook_url} (attempt {attempt + 1})")
                
                response = requests.post(
                    webhook_url,
                    json=payload_dict,
                    headers=headers,
                    timeout=30  # 30 second timeout
                )
                
                if response.status_code in [200, 201, 202, 204]:
                    print(f"Webhook sent successfully to {webhook_url}")
                    return True
                else:
                    print(f"Webhook failed with status {response.status_code}: {response.text}")
                    
            except requests.exceptions.Timeout:
                print(f"Webhook timeout for {webhook_url} (attempt {attempt + 1})")
            except requests.exceptions.ConnectionError:
                print(f"Webhook connection error for {webhook_url} (attempt {attempt + 1})")
            except Exception as e:
                print(f"Webhook error for {webhook_url}: {str(e)} (attempt {attempt + 1})")
            
            # Don't retry on the last attempt
            if attempt < max_retries:
                print(f"Retrying webhook in 2 seconds...")
                import time
                time.sleep(2)
        
        print(f"Failed to send webhook to {webhook_url} after {max_retries + 1} attempts")
        return False
    
    @staticmethod
    def create_success_payload(
        processing_id: str,
        document_id: str,
        document_name: str,
        extracted_data: Dict[str, Any],
        processing_time: str
    ) -> WebhookPayload:
        """Create a success webhook payload."""
        return WebhookPayload(
            processing_id=processing_id,
            document_id=document_id,
            document_name=document_name,
            status="completed",
            timestamp=datetime.now().isoformat(),
            extracted_data=extracted_data,
            processing_time=processing_time
        )
    
    @staticmethod
    def create_error_payload(
        processing_id: str,
        document_id: str,
        document_name: str,
        error_message: str
    ) -> WebhookPayload:
        """Create an error webhook payload."""
        return WebhookPayload(
            processing_id=processing_id,
            document_id=document_id,
            document_name=document_name,
            status="failed",
            timestamp=datetime.now().isoformat(),
            error=error_message
        )


# Global webhook service instance
webhook_service = WebhookService()
