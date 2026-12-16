from pydantic import BaseModel, Field, validator, ConfigDict
from typing import Optional
from bson.objectid import ObjectId

class Project(BaseModel):
    id: Optional[ObjectId] = Field(None, alias="_id")
    project_id: str = Field(..., min_lenght=1)

    @validator("project_id")
    def validate_project_id(cls, value):

        if not value.isalnum():
            raise ValueError('Project_id must be alphameric')
        
        return value

    model_config = ConfigDict(
        arbitrary_types_allowed=True
    )

    @classmethod
    def get_indexes(cls):
        return[
            {
                "key": [
                    ("project_id", 1)
                ],
                "name":"project_id_index_1",
                "unique": True
            }
        ]
