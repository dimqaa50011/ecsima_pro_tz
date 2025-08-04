import argparse
import asyncio

from src.parsers.rostender import RosTenderParser


def main():
    # Создаем парсер аргументов
    parser = argparse.ArgumentParser(description="Парсер тендеров")

    # Добавляем аргументы
    parser.add_argument(
        "output_file", type=str, help="Имя CSV файла для получения результата"
    )

    parser.add_argument(
        "--max",
        type=int,
        default=None,
        help="Максимальное количество обрабатываемых записей (по умолчанию - 100)",
    )

    args = parser.parse_args()

    print(args)

    ros_tender = RosTenderParser()
    asyncio.run(ros_tender.start(max_tenders=args.max, filename=args.output_file))


if __name__ == "__main__":
    main()
