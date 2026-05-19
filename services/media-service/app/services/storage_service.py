import os
from typing import Any, BinaryIO

import boto3
from botocore.config import Config

from app.config import settings


class StorageService:
    def __init__(
        self,
        bucket_name: str | None = None,
        region: str | None = None,
        endpoint_url: str | None = None,
    ):
        self.bucket_name = bucket_name or settings.S3_BUCKET
        self.region = region or settings.S3_REGION
        self.endpoint_url = endpoint_url or settings.S3_ENDPOINT
        self.backend = settings.STORAGE_BACKEND

        if self.backend == "s3":
            self.client = boto3.client(
                "s3",
                region_name=self.region,
                endpoint_url=self.endpoint_url,
                config=Config(signature_version="s3v4", retries={"max_attempts": 3}),
            )

    async def upload_fileobj(self, fileobj: BinaryIO, key: str, content_type: str) -> str:
        if self.backend == "s3":
            self.client.upload_fileobj(
                fileobj,
                self.bucket_name,
                key,
                ExtraArgs={"ContentType": content_type},
            )
        return self.get_file_url(key)

    async def upload_bytes(self, data: bytes, key: str, content_type: str = "application/octet-stream") -> str:
        if self.backend == "s3":
            import io
            buf = io.BytesIO(data)
            self.client.upload_fileobj(
                buf,
                self.bucket_name,
                key,
                ExtraArgs={"ContentType": content_type},
            )
        return self.get_file_url(key)

    async def upload_file(self, local_path: str, key: str, content_type: str) -> str:
        if self.backend == "s3":
            self.client.upload_file(
                local_path,
                self.bucket_name,
                key,
                ExtraArgs={"ContentType": content_type},
            )
        return self.get_file_url(key)

    async def download_file(self, key: str, local_path: str) -> str:
        os.makedirs(os.path.dirname(local_path), exist_ok=True)
        if self.backend == "s3":
            self.client.download_file(self.bucket_name, key, local_path)
        return local_path

    async def delete_file(self, key: str) -> bool:
        try:
            if self.backend == "s3":
                self.client.delete_object(Bucket=self.bucket_name, Key=key)
            return True
        except Exception:
            return False

    async def merge_chunks(self, chunk_keys: list[str], output_key: str) -> str:
        if self.backend == "s3":
            import io
            merged = io.BytesIO()
            for ck in chunk_keys:
                obj = self.client.get_object(Bucket=self.bucket_name, Key=ck)
                merged.write(obj["Body"].read())
            merged.seek(0)
            self.client.upload_fileobj(
                merged,
                self.bucket_name,
                output_key,
                ExtraArgs={"ContentType": "application/octet-stream"},
            )
        return self.get_file_url(output_key)

    async def generate_presigned_post(
        self, key: str, content_type: str, expires_in: int = 3600
    ) -> dict:
        return self.client.generate_presigned_post(
            Bucket=self.bucket_name,
            Key=key,
            Fields={"Content-Type": content_type},
            Conditions=[{"Content-Type": content_type}],
            ExpiresIn=expires_in,
        )

    async def generate_presigned_get(self, key: str, expires_in: int = 3600) -> str:
        return self.client.generate_presigned_url(
            "get_object",
            Params={"Bucket": self.bucket_name, "Key": key},
            ExpiresIn=expires_in,
        )

    async def list_keys(self, prefix: str) -> list[str]:
        if self.backend == "s3":
            keys = []
            paginator = self.client.get_paginator("list_objects_v2")
            for page in paginator.paginate(Bucket=self.bucket_name, Prefix=prefix):
                for obj in page.get("Contents", []):
                    keys.append(obj["Key"])
            return keys
        return []

    async def get_file_size(self, key: str) -> int:
        if self.backend == "s3":
            try:
                resp = self.client.head_object(Bucket=self.bucket_name, Key=key)
                return resp["ContentLength"]
            except Exception:
                return 0
        return 0

    async def file_exists(self, key: str) -> bool:
        if self.backend == "s3":
            try:
                self.client.head_object(Bucket=self.bucket_name, Key=key)
                return True
            except Exception:
                return False
        return False

    def get_file_url(self, key: str) -> str:
        return f"{settings.CDN_URL}/{key}"


storage_service = StorageService()
