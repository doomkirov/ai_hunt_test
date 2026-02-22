from database.models import AppleModel


def serialize_apples_data(apples: list[AppleModel]) -> list[dict]:
    """
    Приводит все данные о яблоках к списку словарей.
    :param apples: Список яблок, по которым формируем ответ.
    :return: Список словарей с данными.
    """
    result = []
    for apple in apples:
        data = {
            'apple_id': apple.id,
            'apple_data': str(apple.data),
        }
        result.append(data)
    return result
