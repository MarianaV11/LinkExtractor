from locust import HttpUser, task, between, events
import random
import time
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# URLs a serem testadas
URLS = [
    "http://example.com/",
    "https://www.wikipedia.org/",
    "https://www.python.org/",
    "https://www.github.com/",
    "https://www.stackoverflow.com/",
    "https://www.reddit.com/",
    "https://www.medium.com/",
    "https://www.nytimes.com/",
    "https://www.bbc.com/",
    "https://www.cnn.com/",
]

metrics_data = []


class LinkExtractorRubyUser(HttpUser):
    wait_time = between(1, 3)

    @task
    def extract_links(self):
        for i in range(10):
            url_to_test = random.choice(URLS)
            start_time = time.time()

            with self.client.get(
                f"/api/{url_to_test}", catch_response=True
            ) as response:
                elapsed = (time.time() - start_time) * 1000  # tempo em ms
                status = (
                    "success"
                    if response.status_code == 200
                    else f"fail_{response.status_code}"
                )

                if response.status_code == 200:
                    response.success()
                else:
                    response.failure(f"Status {response.status_code}")

                metrics_data.append(
                    {
                        "request_number": i + 1,
                        "url": url_to_test,
                        "status": status,
                        "response_time_ms": round(elapsed, 2),
                        "timestamp": time.time(),
                    }
                )


@events.test_stop.add_listener
def on_test_stop(environment, **kwargs):
    """Gera métricas e gráficos automaticamente ao final do teste"""
    if not metrics_data:
        print("\n⚠️ Nenhum dado coletado!")
        return

    df = pd.DataFrame(metrics_data)

    df["response_time_ms"] = pd.to_numeric(df["response_time_ms"], errors="coerce")

    mean_time = df["response_time_ms"].mean()
    median_time = df["response_time_ms"].median()
    std_dev = df["response_time_ms"].std()
    min_time = df["response_time_ms"].min()
    max_time = df["response_time_ms"].max()
    p90_time = np.percentile(df["response_time_ms"], 90)
    p95_time = np.percentile(df["response_time_ms"], 95)
    success_rate = (df["status"] == "success").mean() * 100
    total_requests = len(df)

    duration_s = (
        df["timestamp"].max() - df["timestamp"].min() if total_requests > 1 else 1
    )
    throughput = total_requests / duration_s

    summary = pd.DataFrame(
        {
            "Média (ms)": [round(mean_time, 2)],
            "Mediana (ms)": [round(median_time, 2)],
            "Desvio Padrão (ms)": [round(std_dev, 2)],
            "Tempo Mínimo (ms)": [round(min_time, 2)],
            "Tempo Máximo (ms)": [round(max_time, 2)],
            "Percentil 90 (ms)": [round(p90_time, 2)],
            "Percentil 95 (ms)": [round(p95_time, 2)],
            "Taxa de sucesso (%)": [round(success_rate, 2)],
            "Total de requisições": [total_requests],
            "Throughput (req/s)": [round(throughput, 2)],
        }
    )

    timestamp = int(time.time())
    output_file = f"linkextractor_ruby_metrics_{timestamp}.xlsx"

    with pd.ExcelWriter(output_file, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Dados Detalhados", index=False)
        summary.to_excel(writer, sheet_name="Resumo", index=False)

    print(f"\n✅ Resultados salvos em: {output_file}")

    # ============================
    # 📊 GERAÇÃO DOS GRÁFICOS PNG
    # ============================

    # 1️⃣ Evolução do tempo de resposta
    plt.figure(figsize=(10, 5))
    plt.plot(df["timestamp"], df["response_time_ms"], marker="o", linestyle="-")
    plt.title("Evolução dos Tempos de Resposta")
    plt.xlabel("Tempo (s)")
    plt.ylabel("Tempo de resposta (ms)")
    plt.grid(True)
    plt.tight_layout()
    plt.savefig(f"grafico_evolucao_{timestamp}.png")
    plt.close()

    # 2️⃣ Histograma dos tempos
    plt.figure(figsize=(8, 5))
    plt.hist(df["response_time_ms"], bins=30, edgecolor="black")
    plt.title("Distribuição dos Tempos de Resposta")
    plt.xlabel("Tempo de resposta (ms)")
    plt.ylabel("Frequência")
    plt.grid(True, linestyle="--", alpha=0.6)
    plt.tight_layout()
    plt.savefig(f"grafico_histograma_{timestamp}.png")
    plt.close()

    # 3️⃣ Taxa de sucesso vs falha
    plt.figure(figsize=(6, 6))
    status_counts = df["status"].value_counts()
    plt.pie(status_counts, labels=status_counts.index, autopct="%1.1f%%", startangle=90)
    plt.title("Taxa de Sucesso vs Falha")
    plt.tight_layout()
    plt.savefig(f"grafico_taxa_sucesso_{timestamp}.png")
    plt.close()

    print(f"\n📊 Gráficos salvos como:")
    print(f"   - grafico_evolucao_{timestamp}.png")
    print(f"   - grafico_histograma_{timestamp}.png")
    print(f"   - grafico_taxa_sucesso_{timestamp}.png")


# 🕒 Tempo máximo de execução (5 minutos)
MAX_DURATION = 300


@events.init.add_listener
def on_locust_init(environment, **_kwargs):
    """Interrompe o teste automaticamente após 5 minutos"""
    import threading

    def stop_test_after_delay():
        time.sleep(MAX_DURATION)
        environment.process_exit_code = 0
        environment.runner.quit()
        print("\n⏰ Tempo limite atingido! Teste encerrado automaticamente.")

    threading.Thread(target=stop_test_after_delay, daemon=True).start()
