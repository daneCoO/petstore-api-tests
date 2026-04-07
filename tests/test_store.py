
import pytest
import httpx


@pytest.mark.asyncio
async def test_get_inventory(base_url):
    async with httpx.AsyncClient(base_url=base_url) as client:
        
        #Получение инвентаря
        response = await client.get("/store/inventory")

        print(response.status_code)
        print(response.text)

        assert response.status_code == 200


    
@pytest.mark.asyncio
async def test_order_cycle(base_url):
    async with httpx.AsyncClient(base_url=base_url) as client:
        order = {
            "id": 111111,
            "petId": 1,
            "quantity": 1,
            "status": "placed",
            "complete": True
        }
        #Создание заказа
        create_response = await client.post("/store/order", json=order)
        assert create_response.status_code == 200
        #Получение заказа по ID
        get_response = await client.get(f"/store/order/{order['id']}")
        assert get_response.status_code == 200
        #Удаление заказа
        delete_response = await client.delete(f"/store/order/{order['id']}")
        assert delete_response.status_code == 200