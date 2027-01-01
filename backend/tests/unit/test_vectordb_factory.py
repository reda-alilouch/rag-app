from types import SimpleNamespace

import pytest

from src.stores import VectorDBProviderFactory
from src.stores.vectordb.providers import PGVectorProvider, QdrantProvider


@pytest.fixture
def factory(tmp_path):
    config = SimpleNamespace(
        VECTOR_DB_PATH="qdrant",
        VECTOR_DB_DISTANCE_METHOD="cosine",
        VECTOR_DB_PGVEC_INDEX_THRESHOLD=100,
        EMBEDDING_MODEL_SIZE=3,
    )
    factory = VectorDBProviderFactory(config, db_client="client")
    factory.base_controller.database_dir = str(tmp_path)
    return factory


def test_create_pgvector(factory):
    provider = factory.create("PGVECTOR")

    assert isinstance(provider, PGVectorProvider)
    assert provider.db_client == "client"
    assert provider.default_vector_size == 3
    assert provider.distance_method == "vector_cosine_ops"


def test_create_qdrant(factory):
    assert isinstance(factory.create("QDRANT"), QdrantProvider)


def test_unknown_provider(factory):
    assert factory.create("INCONNU") is None


async def test_qdrant_must_be_connected_before_search(factory):
    with pytest.raises(RuntimeError):
        await factory.create("QDRANT").search_by_vector("a", [1, 0, 0])


@pytest.fixture
async def qdrant(factory):
    provider = factory.create("QDRANT")
    await provider.connect()
    yield provider
    await provider.disconnect()


async def test_qdrant_create_insert_search(qdrant):
    assert await qdrant.create_collection("a", embedding_size=3) is True
    assert await qdrant.create_collection("a", embedding_size=3) is False
    assert await qdrant.insert_many(
        "a", ["x", "y"], [[[1, 0, 0]], [[0, 1, 0]]], record_ids=[1, 2]
    )
    assert await qdrant.insert_one("a", "z", [0, 0, 1], record_id=3)

    results = await qdrant.search_by_vector("a", [0, 1, 0], limit=1)

    assert [r.text for r in results] == ["y"]
    assert (await qdrant.get_collection_info("a"))["record_count"] == 3
    assert await qdrant.list_all_collections() == ["a"]


async def test_qdrant_reset_and_delete(qdrant):
    await qdrant.create_collection("a", embedding_size=3)
    await qdrant.insert_one("a", "z", [0, 0, 1], record_id=1)

    await qdrant.create_collection("a", embedding_size=3, do_reset=True)
    assert (await qdrant.get_collection_info("a"))["record_count"] == 0

    await qdrant.delete_collection("a")
    assert not await qdrant.is_collection_existed("a")


async def test_qdrant_missing_collection(qdrant):
    assert await qdrant.get_collection_info("a") is None
    assert await qdrant.search_by_vector("a", [1, 0, 0]) is None
    assert await qdrant.insert_one("a", "z", [0, 0, 1], record_id=1) is False
