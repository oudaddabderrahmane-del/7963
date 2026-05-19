import gzip
import lz4.frame
import zstandard as zstd
import orjson
from typing import Any, Dict, Optional
from fastapi.responses import Response
from fastapi import Request

from app.config import settings, CompressionEnum


class CompressionMiddleware:
    def __init__(self, min_size: int = 1024, level: int = 3):
        self.min_size = min_size
        self.level = level

    async def compress(self, content: bytes,
                        encoding: CompressionEnum) -> bytes:
        if len(content) < self.min_size:
            return content

        if encoding == CompressionEnum.gzip:
            return gzip.compress(content, compresslevel=self.level)
        elif encoding == CompressionEnum.lz4:
            return lz4.frame.compress(content, compression_level=self.level)
        elif encoding == CompressionEnum.zstd:
            cctx = zstd.ZstdCompressor(level=self.level)
            return cctx.compress(content)
        return content

    async def decompress(self, content: bytes,
                          encoding: CompressionEnum) -> bytes:
        if encoding == CompressionEnum.gzip:
            return gzip.decompress(content)
        elif encoding == CompressionEnum.lz4:
            return lz4.frame.decompress(content)
        elif encoding == CompressionEnum.zstd:
            dctx = zstd.ZstdDecompressor()
            return dctx.decompress(content)
        return content


class ORJSONResponse(Response):
    media_type = "application/json"

    def render(self, content: Any) -> bytes:
        return orjson.dumps(
            content,
            default=str,
            option=orjson.OPT_SERIALIZE_NUMPY | orjson.OPT_APPEND_NEWLINE,
        )


class CompressedORJSONResponse(ORJSONResponse):
    def render(self, content: Any) -> bytes:
        data = super().render(content)
        if len(data) >= 1024:
            compression = settings.response_compression
            if compression == CompressionEnum.gzip:
                return gzip.compress(data, compresslevel=settings.compression_level)
            elif compression == CompressionEnum.lz4:
                return lz4.frame.compress(data, compression_level=settings.compression_level)
            elif compression == CompressionEnum.zstd:
                cctx = zstd.ZstdCompressor(level=settings.compression_level)
                return cctx.compress(data)
        return data


def json_response(content: Any,
                   compress: bool = True) -> ORJSONResponse:
    if compress and settings.response_compression != CompressionEnum.none:
        return CompressedORJSONResponse(content)
    return ORJSONResponse(content)
