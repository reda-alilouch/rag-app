import pytest
from sqlalchemy.exc import IntegrityError

from src.db_schemas import Asset, Chunk, Project
from src.models import AssetModel, ChunkModel, ProjectModel


@pytest.fixture
async def project(db_client):
    return await ProjectModel(db_client).create_project(Project())


@pytest.fixture
async def asset(db_client, project):
    return await AssetModel(db_client).create_asset(make_asset(project.project_id))


def make_asset(project_id, name="a.txt", asset_type="file"):
    return Asset(
        asset_project_id=project_id, asset_type=asset_type, asset_name=name, asset_size=1
    )


def make_chunks(asset, count):
    return [
        Chunk(
            chunk_text=f"texte {i}",
            chunk_metadata={},
            chunk_order=i + 1,
            chunk_project_id=asset.asset_project_id,
            chunk_asset_id=asset.asset_id,
        )
        for i in range(count)
    ]


# ------------------------------- ProjectModel -------------------------------


async def test_get_project_or_create_one_creates_only_once(db_client):
    model = await ProjectModel.create_instance(db_client)

    first = await model.get_project_or_create_one(project_id=7)
    second = await model.get_project_or_create_one(project_id=7)

    assert first.project_id == second.project_id == 7
    assert first.project_uuid == second.project_uuid


async def test_create_new_project_skips_chosen_ids(db_client):
    model = ProjectModel(db_client)
    await model.get_project_or_create_one(project_id=30)

    assert (await model.create_new_project()).project_id == 31
    assert (await model.create_new_project()).project_id == 32


async def test_get_all_projects(db_client, project):
    projects, total_pages = await ProjectModel(db_client).get_all_projects()

    assert [p.project_id for p in projects] == [project.project_id]
    assert total_pages == 1


# -------------------------------- AssetModel --------------------------------


async def test_get_all_project_assets_filters_project_and_type(db_client, project, asset):
    model = await AssetModel.create_instance(db_client)
    other = await ProjectModel(db_client).create_new_project()
    await model.create_asset(make_asset(other.project_id))
    await model.create_asset(make_asset(project.project_id, asset_type="autre"))

    records = await model.get_all_project_assets(project.project_id, "file")

    assert [r.asset_id for r in records] == [asset.asset_id]


async def test_create_asset_requires_an_existing_project(db_client):
    with pytest.raises(IntegrityError):
        await AssetModel(db_client).create_asset(make_asset(999))


async def test_get_asset_record_by_name(db_client, project, asset):
    record = await AssetModel(db_client).get_asset_record(project.project_id, "a.txt")

    assert record is not None
    assert record.asset_id == asset.asset_id


# -------------------------------- ChunkModel --------------------------------


async def test_insert_count_and_paginate_chunks(db_client, asset):
    model = await ChunkModel.create_instance(db_client)
    project_id = asset.asset_project_id

    assert await model.insert_many_chunks(make_chunks(asset, 7), batch_size=3) == 7
    assert await model.get_total_chunks_count(project_id) == 7

    sizes = [
        len(await model.get_project_chunks(project_id, page_no=page, page_size=3))
        for page in (1, 2, 3, 4)
    ]
    assert sizes == [3, 3, 1, 0]


async def test_create_chunk(db_client, asset):
    chunk = await ChunkModel(db_client).create_chunk(make_chunks(asset, 1)[0])

    assert chunk.chunk_id is not None


async def test_delete_chunks_of_one_project(db_client, asset):
    model = ChunkModel(db_client)
    other = await ProjectModel(db_client).create_new_project()
    other_asset = await AssetModel(db_client).create_asset(make_asset(other.project_id))
    await model.insert_many_chunks(make_chunks(asset, 3))
    await model.insert_many_chunks(make_chunks(other_asset, 2))

    assert await model.delete_chunk_by_project_id(asset.asset_project_id) == 3
    assert await model.get_total_chunks_count(asset.asset_project_id) == 0
    assert await model.get_total_chunks_count(other.project_id) == 2


async def test_get_chunk(db_client, asset):
    chunk = await ChunkModel(db_client).create_chunk(make_chunks(asset, 1)[0])

    assert (await ChunkModel(db_client).get_chunk(chunk.chunk_id)).chunk_text == "texte 0"
