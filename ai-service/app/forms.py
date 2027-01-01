from fastapi import HTTPException, UploadFile
from pydantic import BaseModel, Field

NAME = r"^[\w\s-]*\w[\w\s-]*$"
ANSWERS = ("size", "pieces", "cups", "oil", "people", "grams", "eaten")


class Answers(BaseModel):
    size: str | None = Field(None, description="very_small, small, normal, "
                             "large or very_large: one person's portion")
    pieces: str | None = Field(None, description="0 to 20 in steps of 0.5: "
                               "pieces of meat, or of the dish itself")
    cups: str | None = Field(None, description="0 to 10 in steps of 0.5: "
                             "cups of cooked rice, pasta or bulgur")
    oil: str | None = Field(None, description="low, normal or high")
    people: str | None = Field(None, description="1 to 20: how many share "
                               "the plate")
    grams: str | None = Field(None, description="weight of the food when "
                              "the user knows it")
    eaten: str | None = Field(None, description="how much one person ate: "
                              "0.5 is half of the share, 2 is two plates")

    def raw(self):
        return {name: getattr(self, name) for name in ANSWERS}


class Photo(Answers):
    file: UploadFile | None = Field(None, description="the food photo")
    foods: str | None = Field(None, max_length=400, description="what the "
                              "user says is on the plate, as /chat returns "
                              "it: label or label=pieces, comma separated")

    def read(self, most_mb):
        limit = most_mb * 1024 * 1024
        data = self.file.file.read(limit + 1) if self.file else b""
        if len(data) > limit:
            raise HTTPException(413, "الصورة كبيرة جداً")
        return data


class PhotoOrLink(Photo):
    url: str | None = Field(None, description="a link to the photo")


class Again(Answers):
    token: str = Field(max_length=64, description="token of the photo")
    food: int = Field(0, ge=0, description="id of the food in the photo")
    label: str | None = Field(None, max_length=40, pattern=NAME,
                              description="the name the user picked, if "
                              "not the first one")


class Name(BaseModel):
    token: str = Field(max_length=64)
    food: int = Field(0, ge=0)
    label: str = Field(max_length=40, pattern=NAME)


class Weight(BaseModel):
    token: str = Field(max_length=64)
    food: int = Field(0, ge=0)
    grams: float = Field(gt=0, le=5000)
