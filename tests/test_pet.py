import pytest
import httpx
import allure


@pytest.mark.asyncio
async def test_get_pets(base_url):
    async with httpx.AsyncClient(base_url=base_url) as client:
        
        #Поиск по статусу
        response = await client.get("/pet/findByStatus?status=available")

        print(response.status_code)
        print(response.text)

        assert response.status_code == 200


@pytest.mark.asyncio
async def test_get_by_tags(base_url):
    async with httpx.AsyncClient(base_url=base_url) as client:

        pet = {
            "id": 888888,
            "name": "TagPet",
            "status": "available",
            "photoUrls": ["url1"],
            "tags": [
                {"id": 1, "name": "mytag"}
            ]
        }

        #Создание питомца

        create_response = await client.post("/pet", json=pet)
        assert create_response.status_code == 200
        
        #Поиск по тегам

        get_response = await client.get("/pet/findByTags?tags=mytag")

        assert get_response.status_code == 200

        data = get_response.json()
        
        assert any(p["id"] == pet["id"] for p in data)

        await client.delete(f"/pet/{pet['id']}")

@pytest.mark.asyncio
async def test_create_pet(base_url):
    async with httpx.AsyncClient(base_url=base_url) as client:

        pet = {
            "id": 123456,
            "name": "Barsik",
            "status": "available"
        }
        #Создание питомца
        response = await client.post("/pet", json=pet)

        print(response.status_code)
        print(response.json())

        assert response.status_code == 200

        await client.delete(f"/pet/{pet['id']}")


@allure.title("Жизненный цикл питомца")
@allure.description("Создание → получение → удаление питомца")
@pytest.mark.asyncio
async def test_pet_cycle(base_url):
    async with httpx.AsyncClient(base_url=base_url) as client:

        pet = {
            "id": 777777,
            "name": "Felix",
            "status": "available"
        }

        with allure.step("Создание питомца"): 
            create_response = await client.post("/pet", json=pet)
            assert create_response.status_code == 200

        with allure.step("Получение по ID"):
            get_response  = await client.get(f"/pet/{pet['id']}")
            assert get_response.status_code == 200
            assert get_response.json()["name"] == "Felix"

        with allure.step("Удаление питомца"):
            delete_response = await client.delete(f"/pet/{pet['id']}")
            assert delete_response.status_code == 200

        with allure.step("Проверка, что питомца нет после удаления"):
            get_after_delete = await client.get(f"/pet/{pet['id']}")
            assert get_after_delete.status_code == 404



@pytest.mark.asyncio
async def test_update_pet(base_url):
    async with httpx.AsyncClient(base_url=base_url) as client:

        pet = {
              "id": 555555,
            "name": "Snezhok",
            "status": "available",
            "category": {
                "id": 1,
                "name": "Cats"
            },
            "photoUrls": ["url1"],
            "tags": [
                {"id": 1, "name": "tag1"}
            ]
        }
        #Создание питомца
        create_response = await client.post("/pet", json=pet)

        #Обновление питомца
        pet["name"] = "Murzik"
        pet["status"] = "sold"

        response = await client.put("/pet", json=pet)

        assert response.status_code == 200

        #Получение по ID
        get_response = await client.get(f"/pet/{pet['id']}")
        data = get_response.json()

        assert data["name"] == "Murzik"
        assert data["status"] == "sold"


        await client.delete(f"/pet/{pet['id']}")


@pytest.mark.asyncio
async def test_get_pet_not_found(base_url):
    async with httpx.AsyncClient(base_url=base_url) as client:

        response = await client.get("/pet/999999999")

        assert response.status_code == 404



