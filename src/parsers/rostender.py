import asyncio
import csv
from dataclasses import asdict, dataclass
from typing import NamedTuple

from aiohttp.client import ClientSession
from loguru import logger
from lxml import html

from .base import BaseTenderParser


@dataclass
class Data:
    title: str
    description: str
    link: str
    start_price: str
    end_date: str
    placement_method: str
    place: str
    branches: str


class RosTenderParser(BaseTenderParser):
    base_url = "https://rostender.info"
    default_tenders_count = 100
    defaulr_filename = "tenders.csv"

    def __get_url(self, url: str):
        return f"{self.base_url}/{url.strip('/')}"

    async def start(self, filename: str | None = None, max_tenders: int | None = None):
        filename = filename or self.defaulr_filename
        max_tenders = max_tenders or self.default_tenders_count

        result = []
        page = 1

        while len(result) < max_tenders:
            result += await self._get_tenders(page)
            page += 1

        self._save(result[:max_tenders], filename)

    def _save(self, data: list[Data], filename: str):
        with open(filename, "w", encoding="utf-8") as fp:
            writer = csv.DictWriter(fp, Data.__annotations__.keys())
            writer.writeheader()
            writer.writerows([asdict(d) for d in data])

    async def _get_tenders(self, page_number: int) -> list[Data]:
        _url = self.__get_url("extsearch")
        logger.info(f"Open page {_url}")
        async with ClientSession() as sess:
            async with sess.get(_url, params={"page": page_number}) as resp:
                dom: html.HtmlElement = html.fromstring(await resp.text())

                blocks: list[html.HtmlElement] = dom.xpath(
                    "//div[@class='tender-row__wrapper']"
                )

                res = []

                for block in blocks:

                    descr_info: html.HtmlElement = block.xpath(
                        ".//a[contains(@class, 'tender-info__description')]"
                    )
                    if not descr_info:
                        logger.warning("Тендеры не найдены")
                        return

                    description = descr_info[0].xpath("normalize-space(.)")
                    link = descr_info[0].attrib.get("href")
                    branches = block.xpath(
                        "normalize-space(.//a[@class='list-branches__link']/text())"
                    )
                    url_ = f"{link}"
                    async with sess.get(self.__get_url(url_)) as detail_resp:
                        dom: html.HtmlElement = html.fromstring(
                            await detail_resp.text()
                        )

                        title = dom.xpath("normalize-space(//h1)")
                        start_price = dom.xpath(
                            "normalize-space(//div[@class='tender-body__block']//span[@class='tender-body__text'])"
                        )
                        place = dom.xpath("normalize-space(//div[@data-id='place'])")
                        end_date = dom.xpath(
                            "normalize-space(//div[@class='tender-body__block n4']//span[@class='tender-body__field'])"
                        )

                        placement_method = dom.xpath(
                            "normalize-space(//span[@class='hoveredPopupTooltip'])"
                        )

                        res.append(
                            Data(
                                title=title,
                                description=description,
                                start_price=start_price,
                                end_date=end_date,
                                placement_method=placement_method,
                                place=place,
                                link=self.__get_url(link),
                                branches=branches,
                            )
                        )
            return res
