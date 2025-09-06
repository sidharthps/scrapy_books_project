import scrapy


class BooksScraper(scrapy.Spider):
    name = 'books'
    start_urls = ['https://books.toscrape.com']
    
    def parse(self, response):
        if response.status !=200:
            return

        xpath_urls = "//article[@class='product_pod']//a/@href"
        xpath_pagination = "//li[@class='next']//a/@href"
        
        product_page_urls = response.xpath(xpath_urls).getall()
        for url in product_page_urls:
            url = self.clean_url(url)
            # self.log(f'product url-------------->{url}')
            yield scrapy.Request(url, callback=self.product_page)

        pagination_url = response.xpath(xpath_pagination).get()
        if pagination_url:
            pagination_url = self.clean_url(pagination_url)
            # self.log(f'pagination-------------->{pagination_url}')
            yield scrapy.Request(pagination_url, self.parse)
            
    def product_page(self, response):
        if response.status !=200:
            return
        
        product_details = response.css('.product_page')
        title = self.clean_string(product_details.css("div>h1::text").get())
        image_url = response.xpath('//div[@class="item active"]//img/@src').get()
        image_url = image_url.replace('../../', 'https://books.toscrape.com/') if image_url else None
        price = self.clean_string(product_details.css(".price_color::text").get())
        price = price.replace('£', '') if price else None
        availiability = self.clean_string(response.css(".availability::text").getall())
        availiability = availiability.split(' ')[-2].replace('(', '') if availiability else None
        rating = response.css('.star-rating').attrib['class'].split(' ')[-1]
        description = response.xpath('//div[@id="product_description"]/following-sibling::p/text()').get()
        upc = response.xpath('//tr//th[contains(text(),"UPC")]/following-sibling::td/text()').get()
        
        books_data = {
            "Title": title,
            "Image_url": image_url,
            "Price": price,
            "Url": response.url,
            "Availiability_status" : availiability,
            "Rating": rating,
            "Description": description,
            "UPC": upc
        }
        yield(books_data)

    def clean_url(self, url):
        if 'catalogue' not in url:
                url = f'/catalogue/{url}'
        url = f'https://books.toscrape.com/{url}'
        url = url.replace('//catalogue','/catalogue')
        return url

    def clean_string(self, string):
        string = ' '.join(''.join(string).split()).strip() if string else None
        return string
        