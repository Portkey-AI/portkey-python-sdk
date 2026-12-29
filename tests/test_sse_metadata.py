import httpx
import pytest

from portkey_ai.api_resources.streaming import AsyncStream, SSEDecoder, Stream


STREAM = (
    'id: chunk-1\ndata: {"text": "first"}\n\n'
    ": heartbeat\n\n"
    "id: chunk-2\nretry: 1000\n\n"
    'data: {"text": "second"}\n\n'
    "data: [DONE]\n\n"
)


def test_sse_decoder_tracks_event_id_without_emitting_empty_event():
    decoder = SSEDecoder()
    events = list(decoder.iter(iter(STREAM.splitlines())))
    assert [event.data for event in events] == [
        '{"text": "first"}',
        '{"text": "second"}',
        "[DONE]",
    ]
    assert [event.id for event in events] == ["chunk-1", "chunk-2", "chunk-2"]


def test_stream_ignores_metadata_only_events():
    response = httpx.Response(200, text=STREAM)
    with Stream(response=response, cast_to=dict) as stream:
        assert list(stream) == [{"text": "first"}, {"text": "second"}]


@pytest.mark.asyncio
async def test_async_stream_ignores_metadata_only_events():
    response = httpx.Response(200, text=STREAM)
    async with AsyncStream(response=response, cast_to=dict) as stream:
        assert [item async for item in stream] == [
            {"text": "first"},
            {"text": "second"},
        ]


def test_named_ping_and_error_events_preserve_existing_behavior():
    decoder = SSEDecoder()
    events = list(decoder.iter(iter(["event: ping", "", "event: error", ""])))
    assert [event.event for event in events] == ["ping", "error"]
