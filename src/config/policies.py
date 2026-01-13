from src.api.models import PolicyDocument

POLICY_CORPUS: list[PolicyDocument] = [
    {
        "id": "POL-GLOBAL",
        "customer": "GLOBAL",
        "version": "v1",
        "content": """
        Documento: POL-GLOBAL (Standard)
        
        Se non viene trovata alcuna regola specifica per il cliente, applicare lo standard
        di sicurezza massimo: REDACT.
        
        Definizioni delle Azioni:
        - REDACT: Sostituisci l'intero valore con la stringa '[REDACTED]'.
        - HASH: Calcola l'hash SHA-256 del valore (output hex).
        - MASK_LAST_4: Mostra solo gli ultimi 4 caratteri, sostituisci il resto con asterischi (es. ****5678).
        - KEEP: Mantieni il dato in chiaro (nessuna modifica).
        
        Regole di default per tutti i tipi di PII:
        - EMAIL: REDACT
        - PHONE: REDACT
        - NAME: REDACT
        - SSN: REDACT
        - CREDIT_CARD: REDACT
        """
    },
    {
        "id": "POL-ACME-V2",
        "customer": "ACME",
        "version": "v2",
        "content": """
        Documento: POL-ACME-V2 (Cliente: ACME)
        
        Politica di privacy per ACME Corp (Versione 2). I dati di contatto sono sensibili.
        
        Regole specifiche:
        - Le EMAIL devono essere convertite usando HASH per permettere analisi anonime.
            Questo permette di tracciare utenti senza esporre l'email vera.
        
        - I numeri di PHONE devono essere parzialmente oscurati usando MASK_LAST_4 
            per verifica operatore. Gli operatori possono verificare gli ultimi 4 digit.
        
        - I NAME (nomi propri) sono considerati pubblici nel nostro caso, quindi KEEP.
            ACME opera in un contesto B2B dove i nomi sono pubblici.
        """
    },
    {
        "id": "POL-BETA-GEN",
        "customer": "BETA",
        "version": "v1",
        "content": """
        Documento: POL-BETA-GEN (Cliente: BETA)
        
        Politica per BETA Inc. Siamo in un settore altamente regolamentato (healthcare).
        
        Tutto deve essere REDACT per compliance HIPAA, 
        eccetto i PHONE che devono essere KEEP per esigenze di contatto urgenti in caso di emergenze mediche.
        
        Regole specifiche:
        - EMAIL: REDACT
        - PHONE: KEEP (emergenze mediche)
        - NAME: REDACT
        - SSN: REDACT
        - Qualsiasi altro dato: REDACT
        """
    },
]


def get_policy_corpus() -> list[PolicyDocument]:
    """
    restituisce il corpus completo .

    """
    return POLICY_CORPUS


def get_policy_by_id(policy_id: str) -> PolicyDocument | None:
    """Recupera un documento specifico per ID."""
    for policy in POLICY_CORPUS:
        if policy["id"] == policy_id:
            return policy
    return None