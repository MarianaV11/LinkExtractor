# LinkExtractor

LinkExtractor é uma ferramenta de extração de links de páginas web, que pode ser testada via Python ou Ruby containers usando Locust para simulação de carga.

Baseado em:  
- [LinkExtractor GitHub](https://github.com/ibnesayeed/linkextractor/tree/master)  
- [Play With Docker - Microservice Orchestration](https://training.play-with-docker.com/microservice-orchestration/#step-4-link-extractor-api-and-web-front-end-services)

---

## Pré-requisitos

- Docker e Docker Compose instalados
- Locust (`pip install locust`)

---

## Rodando os testes de carga

### Python Container

Após levantar todos os serviços, envie requisições para o container Python com:

```bash
locust -f locustfile.py --host http://localhost:5000
````

### Ruby Container

Após levantar todos os serviços, envie requisições para o container Ruby com:

```bash
locust -f locustfile.py --host http://localhost:4567
```

---

## Funcionalidades

* Extrai links de URLs fornecidas
* Coleta métricas de desempenho com Locust
* Gera planilhas Excel com dados detalhados e resumo
* Cria gráficos PNG de evolução, histograma, boxplot e taxa de sucesso
