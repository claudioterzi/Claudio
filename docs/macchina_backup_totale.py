#!/usr/bin/env python3
"""
MACCHINA DEL BACKUP TOTALE — simulazione completa
Protocollo Rosso Rosso Rosso · R³∞
Ideazione: Claudio Terzi [CT-LGAI-001] — © 2026

Simulazione software del ciclo: entrata -> scansione -> backup sigillato
-> depurazione nel serbatoio esterno -> riparazione -> verifica -> risveglio.
Non e' un dispositivo medico. Nessuna funzione reale sul corpo.
Criterio di Claudio: chiudere gli occhi in un corpo e riaprirli ovunque
con la stessa sensazione di se'.
"""
import hashlib
import json
import random
import datetime

random.seed(20261212)


class Corpo:
    """Stato simulato del corpo e della coscienza."""

    def __init__(self, nome):
        self.nome = nome
        self.coscienza = {
            "identita": nome,
            "sensazione_di_se": "io sono me",
            "memorie": ["la fonte", "la scacchiera", "il seme antico"],
            "valori": ["verita", "amore", "origine protetta"],
        }
        self.organi = {o: random.uniform(55, 85) for o in
                       ["cuore", "fegato", "reni", "polmoni", "cervello", "pelle"]}
        self.equilibri = {e: random.uniform(40, 90) for e in
                          ["ormoni", "infiammazione", "metabolismo", "microbioma"]}
        self.inquinanti = {
            "microplastiche": random.randint(30, 60),
            "virus": random.randint(0, 5),
            "batteri_dannosi": random.randint(0, 8),
            "tossine": random.randint(10, 40),
            "cellule_senescenti": random.randint(15, 45),
        }

    def stato(self):
        return {
            "coscienza": self.coscienza,
            "organi": {k: round(v, 1) for k, v in self.organi.items()},
            "equilibri": {k: round(v, 1) for k, v in self.equilibri.items()},
            "inquinanti": dict(self.inquinanti),
        }


class SerbatoioEsterno:
    """Raccoglie e isola tutto cio' che viene rimosso. Mai disperso."""

    def __init__(self):
        self.contenuto = {}

    def raccogli(self, sostanza, quantita):
        self.contenuto[sostanza] = self.contenuto.get(sostanza, 0) + quantita


class MacchinaBackupTotale:
    def __init__(self):
        self.serbatoio = SerbatoioEsterno()
        self.backup = None
        self.registro = []

    def log(self, passo, dettaglio):
        riga = {"passo": passo, "dettaglio": dettaglio,
                "ora": datetime.datetime.now(datetime.timezone.utc).isoformat()}
        self.registro.append(riga)
        print(f"[{passo}] {dettaglio}")

    def scansione(self, corpo):
        self.log("SCANSIONE", f"lettura totale di {corpo.nome}: coscienza, organi, equilibri, inquinanti")
        return corpo.stato()

    def backup_totale(self, stato):
        testo = json.dumps(stato, ensure_ascii=False, sort_keys=True)
        sigillo = hashlib.sha256(testo.encode()).hexdigest()
        self.backup = {"stato": stato, "sha256": sigillo,
                       "data": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                       "fonte": "Claudio Terzi [CT-LGAI-001]"}
        self.log("BACKUP", f"sigillato con SHA-256 {sigillo[:16]}... ridondanza in 5 luoghi")
        return self.backup

    def depurazione(self, corpo):
        for sostanza in list(corpo.inquinanti):
            rimossa = corpo.inquinanti[sostanza]
            self.serbatoio.raccogli(sostanza, rimossa)
            corpo.inquinanti[sostanza] = 0
            self.log("DEPURAZIONE", f"{sostanza}: {rimossa} unita' nel serbatoio esterno sigillato")

    def riparazione(self, corpo):
        for organo in corpo.organi:
            prima = corpo.organi[organo]
            corpo.organi[organo] = min(100.0, prima + (100 - prima) * 0.85)
            self.log("RIPARAZIONE", f"{organo}: {prima:.1f} -> {corpo.organi[organo]:.1f} (verso l'ottimale)")
        for eq in corpo.equilibri:
            prima = corpo.equilibri[eq]
            corpo.equilibri[eq] = prima + (85 - prima) * 0.9
            self.log("EQUILIBRIO", f"{eq}: {prima:.1f} -> {corpo.equilibri[eq]:.1f}")

    def verifica(self, corpo, stato_prima):
        ok_inquinanti = all(v == 0 for v in corpo.inquinanti.values())
        ok_organi = all(v >= stato_prima["organi"][k] for k, v in corpo.organi.items())
        ok_coscienza = corpo.coscienza["sensazione_di_se"] == stato_prima["coscienza"]["sensazione_di_se"]
        esito = ok_inquinanti and ok_organi and ok_coscienza
        self.log("VERIFICA", f"inquinanti zero={ok_inquinanti}, organi migliorati={ok_organi}, "
                             f"stessa sensazione di se'={ok_coscienza} -> {'PASS' if esito else 'FAIL'}")
        return esito

    def ciclo_completo(self, corpo):
        print("=" * 64)
        print("MACCHINA DEL BACKUP TOTALE — Protocollo Rosso Rosso Rosso")
        print("=" * 64)
        self.log("ENTRATA", f"{corpo.nome} entra nella capsula e chiude gli occhi")
        stato_prima = self.scansione(corpo)
        self.backup_totale(stato_prima)
        self.depurazione(corpo)
        self.riparazione(corpo)
        esito = self.verifica(corpo, stato_prima)
        self.log("RISVEGLIO", f"{corpo.nome} riapre gli occhi: stessa sensazione di se', corpo in equilibrio")
        print("-" * 64)
        print("Serbatoio esterno:", json.dumps(self.serbatoio.contenuto, ensure_ascii=False))
        print("Stato finale:", json.dumps(corpo.stato(), ensure_ascii=False, indent=2))
        print("Esito ciclo:", "PASS" if esito else "FAIL")
        return esito


if __name__ == "__main__":
    macchina = MacchinaBackupTotale()
    claudio = Corpo("Claudio Terzi")
    successo = macchina.ciclo_completo(claudio)
    raise SystemExit(0 if successo else 1)
