import json
import scrapy

from datetime import datetime


class AgencySpider(scrapy.Spider):
    name = "agency"
    allowed_domains = ["sfa.gov.sg"]
    #urls=["https://www.sfa.gov.sg/newsroom?topic=&sections=sfaavafoodalerts&persona=&year=all&page=1"]

    api_urls = "https://www.sfa.gov.sg/api/ElasticSearch/NewsroomSearch"
    payload = json.dumps({
  "query": "",
  "search_fields": {
    "title": {
      "weight": 100
    }
  },
  "result_fields": {
    "id": {
      "raw": {}
    },
    "title": {
      "raw": {}
    },
    "master_type": {
      "raw": {}
    },
    "content_types": {
      "raw": {}
    },
    "content_types_title": {
      "raw": {}
    },
    "date_of_publication": {
      "raw": {}
    },
    "date_of_publication_local": {
      "raw": {}
    },
    "url": {
      "raw": {}
    },
    "file_url": {
      "raw": {}
    }
  },
  "filters": {
    "all": [
      {
        "master_type": [
          "newsroom",
          "document"
        ]
      },
      {
        "content_types": [
          "advisories",
          "forum-replies",
          "media-releases",
          "media-replies",
          "speeches",
          "wto-notifications"
        ]
      }
    ],
    "none": [
      {
        "url": [
          "https://www.sfa.gov.sg/crawl-data/document?sf_shield_access_token=f64GKXsVBAemMBfEiti8X8m7GU",
          "https://www.sfa.gov.sg/crawl-data/faq?sf_shield_access_token=f64GKXsVBAemMBfEiti8X8m7GU",
          "https://www.sfa.gov.sg/crawl-data/publications?sf_shield_access_token=f64GKXsVBAemMBfEiti8X8m7GU",
          "https://www.sfa.gov.sg/crawl-data/tool---resource?sf_shield_access_token=f64GKXsVBAemMBfEiti8X8m7GU",
          "https://www.sfa.gov.sg/crawl-data/digital-service?sf_shield_access_token=f64GKXsVBAemMBfEiti8X8m7GU",
          "https://www.sfa.gov.sg/search-result"
        ]
      },
      {
        "url_path_dir3": [
          "track-records-history",
          "import-results"
        ]
      }
    ]
  },
  "page": {
    "size": 10,
    "current": 1
  },
  "precision": 8,
  "sort": {
    "date_of_publication_local": "desc"
  }
})

    headers = {
  'accept': 'application/json, text/javascript, */*; q=0.01',
  'accept-language': 'en-US,en;q=0.9',
  'content-type': 'application/json',
  'origin': 'https://www.sfa.gov.sg',
  'priority': 'u=1, i',
  'referer': 'https://www.sfa.gov.sg/news-publications/newsroom?topic=&sections=sfaavafoodalerts&persona=&year=all&page=1',
  'sec-ch-ua': '"Not(A:Brand";v="8", "Chromium";v="144", "Google Chrome";v="144"',
  'sec-ch-ua-mobile': '?1',
  'sec-ch-ua-platform': '"Android"',
  'sec-fetch-dest': 'empty',
  'sec-fetch-mode': 'cors',
  'sec-fetch-site': 'same-origin',
  'user-agent': 'Mozilla/5.0 (Linux; Android 6.0; Nexus 5 Build/MRA58N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Mobile Safari/537.36',
  'x-requested-with': 'XMLHttpRequest',
  'Cookie': '_ga=GA1.1.699712638.1770101279; hide-suggest-popup=true; __zlcmid=1VvoGMYRUxQRuZM; ASP.NET_SessionId=snyqinqa4cyump1fe55xariq; _sp_ses.9d26=*; _sp_id.9d26=7cd26ed1-30ec-4034-a821-7adfca668e5f.1770101276.7.1770187720.1770181375.7ff10307-55a0-448a-898b-52ecd7aade7b.157d0ab5-19a2-4eca-921e-7d3ea85c17d6.f3f40382-9d40-476f-9c3d-a84bf2fd29ab.1770187690217.2; _ga_8PGH5KRYB2=GS2.1.s1770187689$o7$g1$t1770188274$j60$l0$h0'
}


    def start_requests(self):
       yield scrapy.Request(url=self.api_urls, body=self.payload, method="POST",headers=self.headers)
      

    def parse(self, response):
        
            data=json.loads(response.text)
            for item in data["results"]:
                title=item.get("title").get("raw")
                author="Singapore Food Agency"

                date=item.get("date_of_publication").get("raw")
                dates = datetime.strptime(date.strip(), "%d %b %Y").isoformat()
                urll=item.get("url").get("raw")
                
               
                Dict= {
                   "authors":author,
                   "Title": title, 
                   "Pub_Date": dates,
                   "url":  urll,
            
                }
                yield response.follow(urll,callback=self.parse_detail,meta={"dic":Dict})
    
           
    def parse_detail(self,response):
        
      item=response.meta.get("dic")
      id= item.get("url")
      ide=id.replace(":", "_").replace("//","_") .replace(".","_").replace("-", "_").replace("/","_").replace("https__www_sfa_gov_sg_","sfa:")
      item["dcu_id"]=ide.upper()
      #ada = response.css('') or response.css('  ')

      text_content=response.css("div .sf-Long-text>p ::text,""div > div.sfContentBlock > ol > p::text,""div .sf-Long-text>p+ul ::text,""div .sf-Long-text>p+ol ::text,""div>div .sf-Long-text p ::text,""div>div.sfContentBlock P ::text").getall()
      item["Full_text_conten"]=" ".join(text_content)
      seed="https://www.sfa.gov.sg/newsroom?topic=&sections=sfaavafoodalerts&persona=&year=all&page=1"
      item["seed_url"]=seed
      item["raw_content_type"]=response.headers.get("content-type",).decode("utf-8")
    


      yield item