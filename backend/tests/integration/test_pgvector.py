import pytest

from src.db_schemas import Asset, Chunk
from src.models import AssetModel, ChunkModel, ProjectModel
from src.stores.vectordb.providers import PGVectorProvider

NAME = "collection_3_1"


@pytest.fixture
async def provider(db_client):
    provider = PGVectorProvider(
        db_client=db_client, default_vector_size=3, distance_method="cosine", index_threshold=3
    )
    await provider.connect()
    return provider


@pytest.fixture
async def chunk_ids(db_client):
    """La table des vecteurs référence chunks(chunk_id)."""
    project = await ProjectModel(db_client).create_new_project()
    asset = await AssetModel(db_client).create_asset(
        Asset(asset_project_id=project.project_id, asset_type="file", asset_name="a", asset_size=1)
    )
    chunks = [
        Chunk(chunk_text=str(i), chunk_order=i, chunk_project_id=project.project_id, chunk_asset_id=asset.asset_id)
        for i in range(3)
    ]
    await ChunkModel(db_client).insert_many_chunks(chunks)
    return [c.chunk_id for c in chunks]


async def insert(provider, chunk_ids, vectors=((1, 0, 0), (0, 1, 0), (0, 0, 1))):
    # OllamaProvider renvoie une liste de vecteurs pour chaque texte
    return await provider.insert_many(
        collection_name=NAME,
        texts=["x", "y", "z"][: len(vectors)],
        vectors=[[list(v)] for v in vectors],
        record_ids=chunk_ids[: len(vectors)],
    )


async def test_create_and_delete_collection(provider):
    assert not await provider.is_collection_existed(NAME)
    assert await provider.create_collection(NAME, embedding_size=3) is True
    assert await provider.is_collection_existed(NAME)

    # deuxième fois : elle existe déjà
    assert await provider.create_collection(NAME, embedding_size=3) is False

    await provider.delete_collection(NAME)
    assert not await provider.is_collection_existed(NAME)


async def test_create_collection_do_reset_empties_it(provider, chunk_ids):
    await provider.create_collection(NAME, embedding_size=3)
    await insert(provider, chunk_ids)

    await provider.create_collection(NAME, embedding_size=3, do_reset=True)

    assert (await provider.get_collection_info(NAME))["record_count"] == 0


async def test_search_orders_by_similarity(provider, chunk_ids):
    await provider.create_collection(NAME, embedding_size=3)
    assert await insert(provider, chunk_ids) is True

    results = await provider.search_by_vector(NAME, vector=[0.1, 1, 0], limit=2)

    assert [r.text for r in results] == ["y", "x"]
    assert results[0].score > 0.9


async def test_index_is_created_from_the_threshold(provider, chunk_ids):
    await provider.create_collection(NAME, embedding_size=3)
    await insert(provider, chunk_ids, vectors=((1, 0, 0),))
    assert await provider.is_index_existed(NAME) is False

    await insert(provider, chunk_ids)
    assert await provider.is_index_existed(NAME) is True


async def test_insert_one(provider, chunk_ids):
    await provider.create_collection(NAME, embedding_size=3)

    assert await provider.insert_one(NAME, "x", [1, 0, 0], record_id=None) is False
    assert await provider.insert_one(NAME, "x", [1, 0, 0], {"a": "é"}, chunk_ids[0])
    assert (await provider.get_collection_info(NAME))["record_count"] == 1


async def test_missing_collection_returns_false(provider, chunk_ids):
    assert await insert(provider, chunk_ids) is False
    assert await provider.insert_one(NAME, "x", [1, 0, 0], record_id=1) is False
    assert await provider.search_by_vector(NAME, [1, 0, 0], limit=1) is False


async def test_insert_many_rejects_mismatched_ids(provider, chunk_ids):
    await provider.create_collection(NAME, embedding_size=3)

    assert not await provider.insert_many(NAME, ["x"], [[[1, 0, 0]]], record_ids=chunk_ids)


async def test_list_all_collections(provider):
    await provider.create_collection(NAME, embedding_size=3)

    assert await provider.list_all_collections() == [NAME]
