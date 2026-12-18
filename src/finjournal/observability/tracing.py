def setup(app, cfg):
    if not cfg.trace_url:
        return None
    from opentelemetry import trace
    from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
    from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
    from opentelemetry.instrumentation.pika import PikaInstrumentor
    from opentelemetry.instrumentation.psycopg import PsycopgInstrumentor
    from opentelemetry.sdk.resources import Resource
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import BatchSpanProcessor
    from opentelemetry.sdk.trace.sampling import TraceIdRatioBased

    provider = TracerProvider(
        resource=Resource.create({"service.name": "finjournal" if app else "relay"}),
        sampler=TraceIdRatioBased(cfg.sample_rate),
    )
    provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(endpoint=cfg.trace_url)))
    trace.set_tracer_provider(provider)
    if app:
        FastAPIInstrumentor.instrument_app(app, excluded_urls="metrics,health,ready")
    PsycopgInstrumentor().instrument()
    PikaInstrumentor().instrument()
    return provider
