import pytest
import httpx
import asyncio
import allure


@pytest.mark.asyncio
async def test_user_cycle(base_url):
    async with httpx.AsyncClient(base_url=base_url) as client:
        
        user = {
            "id": 222222,
            "username": "testuser123",
            "firstName": "Test",
            "lastName": "User",
            "email": "test@test.com",
            "password": "1234",
            "phone": "123456",
            "userStatus": 1
        }

        #Создание пользователя

        create_response = await client.post("/user", json=user)
        assert create_response.status_code == 200

        #Получение пользователя

        get_response = await client.get(f"/user/{user['username']}")
        assert get_response.status_code == 200
        assert get_response.json()["username"] == user["username"]

        #Обновление пользователя

        user["firstName"] = "UpdatedName"

        update_response = await client.put(f"/user/{user['username']}", json=user)
        assert update_response.status_code == 200

        #Проверяем обновление

        get_updated = await client.get(f"/user/{user['username']}")
        assert get_updated.json()["firstName"] == "UpdatedName"

        #Удаление пользователя

        delete_response = await client.delete(f"/user/{user['username']}")
        assert delete_response.status_code == 200

        #Проверяем удаление

        get_after_delete = await client.get(f"/user/{user['username']}")
        assert get_after_delete.status_code == 404


@pytest.mark.asyncio
async def test_create_userlist(base_url):
    async with httpx.AsyncClient(base_url=base_url) as client:
        
        users = [
            {
                "id": 300001,
                "username": "user1",
                "firstName": "Test",
                "lastName": "One",
                "email": "user1@test.com",
                "password": "1234",
                "phone": "111111",
                "userStatus": 1
            },
            {
                "id": 300002,
                "username": "user2",
                "firstName": "Test",
                "lastName": "Two",
                "email": "user2@test.com",
                "password": "4321",
                "phone": "222222",
                "userStatus": 1
            }
        ]

        #Создание списка пользователей

        create_response = await client.post("/user/createWithList", json=users)
        assert create_response.status_code == 200

        #Проверка, что хотя бы 1 пользователь из списка создался

        get_response = await client.get("/user/user1")
        data = get_response.json()
        assert data["username"] == "user1"


        #Удаление

        await client.delete("/user/user1")
        await client.delete("/user/user2")

@pytest.mark.asyncio
async def test_user_login(base_url):
    async with httpx.AsyncClient(base_url=base_url) as client:
        
        user = {
            "id": 400001,
            "username": "loginuser",
            "firstName": "Test",
            "lastName": "User",
            "email": "login@test.com",
            "password": "1234",
            "phone": "123456",
            "userStatus": 1
        }

        create_response = await client.post("/user", json=user)
        assert create_response.status_code == 200

        #Логин

        login_response = await client.get(
            f"/user/login?username={user['username']}&password={user['password']}"
        )

        assert login_response.status_code == 200

        await client.delete(f"/user/{user['username']}")



@pytest.mark.asyncio
async def test_user_logout(base_url):
    async with httpx.AsyncClient(base_url=base_url) as client:

        logout_response = await client.get("/user/logout")

        assert logout_response.status_code == 200


@pytest.mark.asyncio
async def test_create_user_invalid_data(base_url):
    async with httpx.AsyncClient(base_url=base_url) as client:

        user = {
            "id": None,
            "username": ""
        }

        response = await client.post("/user", json=user)

        assert response.status_code == 200



@pytest.mark.asyncio
async def test_create_users_parallel(base_url):
    async with httpx.AsyncClient(base_url=base_url) as client:

        users = [
            {
                "id": 500001,
                "username": "puser1",
                "password": "1234"
            },
            {
                "id": 500002,
                "username": "puser2",
                "password": "1234"
            }
        ]

        #Параллельное создание

        tasks = [
            client.post("/user", json=user)
            for user in users
        ]

        responses = await asyncio.gather(*tasks)

        #Проверка, что все создались

        for response in responses:
            assert response.status_code == 200

        get_tasks = [
            client.get(f"/user/{user['username']}")
            for user in users
        ]
        
        get_responses = await asyncio.gather(*get_tasks)

        for response in get_responses:
            assert response.status_code == 200

        #Удаление(не параллельное, потому что API нестабилен при параллельном удалении)

        for user in users:
            response = await client.delete(f"/user/{user['username']}")
            assert response.status_code == 200




@allure.title("E2E: пользователь → логин → заказ → удаление")
@allure.description("Полный пользовательский сценарий с заказом")
@pytest.mark.asyncio
async def test_full_user_flow(base_url):
    async with httpx.AsyncClient(base_url=base_url) as client:

        user = {
            "id": 900001,
            "username": "fulluser",
            "firstName": "Full",
            "lastName": "Flow",
            "email": "full@test.com",
            "password": "1234",
            "phone": "123456",
            "userStatus": 1
        }

        with allure.step("Создание пользователя"):
            create_user = await client.post("/user", json=user)
            assert create_user.status_code == 200

        with allure.step("Логин пользователя"):
            login = await client.get(
                f"/user/login?username={user['username']}&password={user['password']}"
            )
            assert login.status_code == 200

        order = {
            "id": 900001,
            "petId": 1,
            "quantity": 1,
            "shipDate": "2026-04-06T20:37:46.917Z",
            "status": "placed",
            "complete": True
        }

        with allure.step("Создание заказа"):
            create_order = await client.post("/store/order", json=order)
            assert create_order.status_code == 200

        with allure.step("Получение заказа"):
            get_order = await client.get(f"/store/order/{order['id']}")
            assert get_order.status_code == 200

        with allure.step("Удаление заказа"):
            delete_order = await client.delete(f"/store/order/{order['id']}")
            assert delete_order.status_code == 200

        with allure.step("Удаление пользователя"):
            delete_user = await client.delete(f"/user/{user['username']}")
            assert delete_user.status_code == 200

        with allure.step("Проверка удаления пользователя"):#
            get_user = await client.get(f"/user/{user['username']}")
            assert get_user.status_code == 404