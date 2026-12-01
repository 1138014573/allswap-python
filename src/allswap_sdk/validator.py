"""Local deterministic 46-chain address and memo/tag validator."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, Field

MemoPolicy = Literal["none", "optional", "recommended"]


@dataclass(frozen=True)
class ChainSpec:
    """Metadata and regex validation specification for a supported network."""

    chain: str
    family: str
    memo_policy: MemoPolicy
    memo_label: str | None = None
    pattern: re.Pattern[str] | None = None
    description: str = ""


class AddressValidationResult(BaseModel):
    """Structured result returned by ``validate_address``."""

    chain: str
    family: str
    address: str
    valid: bool
    memo_policy: MemoPolicy
    memo_label: str | None = None
    memo_provided: bool = False
    warnings: list[str] = Field(default_factory=list)
    error: str | None = None


_EVM_RE = re.compile(r"^0x[0-9a-fA-F]{40}$")
_BTC_RE = re.compile(
    r"^(?:[13][a-km-zA-HJ-NP-Z1-9]{25,34}|bc1[ac-hj-np-z02-9]{11,71})$"
)
_LTC_RE = re.compile(
    r"^(?:[LM3][a-km-zA-HJ-NP-Z1-9]{26,33}|ltc1[ac-hj-np-z02-9]{11,71})$"
)
_DOGE_RE = re.compile(r"^[DA9][a-km-zA-HJ-NP-Z1-9]{25,34}$")
_BCH_RE = re.compile(
    r"^(?:(?:bitcoincash:)?[qp][a-z0-9]{41}|[13][a-km-zA-HJ-NP-Z1-9]{25,34})$"
)
_SOL_RE = re.compile(r"^[1-9A-HJ-NP-Za-km-z]{32,44}$")
_TON_RE = re.compile(r"^(?:(?:EQ|UQ)[A-Za-z0-9_-]{46}|-?\d+:[0-9a-fA-F]{64})$")
_TRON_RE = re.compile(r"^T[1-9A-HJ-NP-Za-km-z]{33}$")
_XRP_RE = re.compile(r"^(?:r[1-9A-HJ-NP-Za-km-z]{24,34}|[XT][1-9A-HJ-NP-Za-km-z]{46})$")
_XLM_RE = re.compile(r"^[GM][A-Z2-7]{55}$")
_SUI_MOVE_RE = re.compile(r"^0x[0-9a-fA-F]{64}$")
_ADA_RE = re.compile(r"^(?:addr1[0-9a-z]{50,110}|Ae2[1-9A-HJ-NP-Za-km-z]{50,100}|DdzFF[1-9A-HJ-NP-Za-km-z]{50,120})$")
_DOT_RE = re.compile(r"^1[1-9A-HJ-NP-Za-km-z]{46,47}$")
_KSM_RE = re.compile(r"^[C-HJ-NP-Z][1-9A-HJ-NP-Za-km-z]{45,47}$")
_NEAR_RE = re.compile(r"^(?:[0-9a-f]{64}|(?:[a-z\d]+[-_])*[a-z\d]+\.(?:near|tg))$")
_HBAR_RE = re.compile(r"^0\.0\.\d{1,10}$")
_ALGO_RE = re.compile(r"^[A-Z2-7]{58}$")
_EOS_RE = re.compile(r"^[a-z1-5.]{1,12}$")
_XMR_RE = re.compile(r"^[48][0-9AB][1-9A-HJ-NP-Za-km-z]{93,104}$")
_ZEC_RE = re.compile(r"^(?:t[13][a-km-zA-HJ-NP-Z1-9]{33}|zs1[a-z0-9]{75}|u1[a-z0-9]{100,250})$")
_XTZ_RE = re.compile(r"^(?:tz[123]|KT1)[1-9A-HJ-NP-Za-km-z]{33}$")
_STX_RE = re.compile(r"^S[PM][0-9A-Z]{38,40}$")
_FIL_RE = re.compile(r"^f[01234][a-zA-Z0-9]{5,100}$")
_ICP_RE = re.compile(r"^(?:[0-9a-fA-F]{64}|(?:[a-z0-9]{5}-){4,10}[a-z0-9]{3})$")
_MINA_RE = re.compile(r"^B62q[1-9A-HJ-NP-Za-km-z]{51}$")
_STARKNET_RE = re.compile(r"^0x[0-9a-fA-F]{63,64}$")
_FLOW_RE = re.compile(r"^0x[0-9a-fA-F]{16}$")
_EGLD_RE = re.compile(r"^erd1[0-9a-z]{58}$")


def _bech32_hrp(hrp: str) -> re.Pattern[str]:
    return re.compile(rf"^{re.escape(hrp)}1[023456789acdefghjklmnpqrstuvwxyz]{{38,58}}$")


def _evm_spec(chain: str, description: str) -> ChainSpec:
    return ChainSpec(chain=chain, family="evm", memo_policy="none", pattern=_EVM_RE, description=description)


def _cosmos_spec(chain: str, hrp: str, description: str) -> ChainSpec:
    return ChainSpec(
        chain=chain,
        family="cosmos",
        memo_policy="recommended",
        memo_label="Memo",
        pattern=_bech32_hrp(hrp),
        description=description,
    )


CHAIN_SPECS: dict[str, ChainSpec] = {
    # UTXO & Bitcoin family (6)
    "bitcoin": ChainSpec("bitcoin", "utxo", "none", pattern=_BTC_RE, description="Bitcoin (P2PKH, P2SH, Bech32/Taproot)"),
    "litecoin": ChainSpec("litecoin", "utxo", "none", pattern=_LTC_RE, description="Litecoin (Legacy, P2SH, Bech32)"),
    "dogecoin": ChainSpec("dogecoin", "utxo", "none", pattern=_DOGE_RE, description="Dogecoin"),
    "bitcoin-cash": ChainSpec("bitcoin-cash", "utxo", "none", pattern=_BCH_RE, description="Bitcoin Cash (CashAddr / Legacy)"),
    "zcash": ChainSpec("zcash", "utxo", "optional", "Memo (shielded)", pattern=_ZEC_RE, description="Zcash (t-addr / Sapling / Unified)"),
    "monero": ChainSpec("monero", "cryptonote", "optional", "Payment ID (integrated)", pattern=_XMR_RE, description="Monero"),
    # EVM & L2s (14)
    "ethereum": _evm_spec("ethereum", "Ethereum Mainnet"),
    "arbitrum": _evm_spec("arbitrum", "Arbitrum One"),
    "optimism": _evm_spec("optimism", "OP Mainnet"),
    "base": _evm_spec("base", "Base"),
    "polygon": _evm_spec("polygon", "Polygon PoS"),
    "bsc": _evm_spec("bsc", "BNB Smart Chain"),
    "avalanche": _evm_spec("avalanche", "Avalanche C-Chain"),
    "gnosis": _evm_spec("gnosis", "Gnosis Chain"),
    "fantom": _evm_spec("fantom", "Fantom Opera"),
    "linea": _evm_spec("linea", "Linea"),
    "scroll": _evm_spec("scroll", "Scroll"),
    "zksync": _evm_spec("zksync", "zkSync Era"),
    "mantle": _evm_spec("mantle", "Mantle"),
    "blast": _evm_spec("blast", "Blast"),
    # High-throughput L1s & Memo-sensitive chains (14)
    "solana": ChainSpec("solana", "solana", "none", pattern=_SOL_RE, description="Solana"),
    "ton": ChainSpec("ton", "ton", "recommended", "Comment / Memo", pattern=_TON_RE, description="The Open Network (TON)"),
    "tron": ChainSpec("tron", "tron", "none", pattern=_TRON_RE, description="TRON"),
    "xrp": ChainSpec("xrp", "xrp", "recommended", "Destination Tag", pattern=_XRP_RE, description="XRP Ledger"),
    "stellar": ChainSpec("stellar", "stellar", "recommended", "Memo", pattern=_XLM_RE, description="Stellar"),
    "hedera": ChainSpec("hedera", "hedera", "recommended", "Memo", pattern=_HBAR_RE, description="Hedera"),
    "eos": ChainSpec("eos", "eos", "recommended", "Memo", pattern=_EOS_RE, description="EOS"),
    "wax": ChainSpec("wax", "eos", "recommended", "Memo", pattern=_EOS_RE, description="WAX"),
    "sui": ChainSpec("sui", "move", "none", pattern=_SUI_MOVE_RE, description="Sui"),
    "aptos": ChainSpec("aptos", "move", "none", pattern=_SUI_MOVE_RE, description="Aptos"),
    "cardano": ChainSpec("cardano", "cardano", "none", pattern=_ADA_RE, description="Cardano"),
    "polkadot": ChainSpec("polkadot", "substrate", "none", pattern=_DOT_RE, description="Polkadot"),
    "kusama": ChainSpec("kusama", "substrate", "none", pattern=_KSM_RE, description="Kusama"),
    "near": ChainSpec("near", "near", "none", pattern=_NEAR_RE, description="NEAR Protocol"),
    # Cosmos / IBC ecosystem (6)
    "cosmos": _cosmos_spec("cosmos", "cosmos", "Cosmos Hub"),
    "osmosis": _cosmos_spec("osmosis", "osmo", "Osmosis"),
    "celestia": _cosmos_spec("celestia", "tia", "Celestia"),
    "injective": _cosmos_spec("injective", "inj", "Injective"),
    "sei": _cosmos_spec("sei", "sei", "Sei"),
    "dydx": _cosmos_spec("dydx", "dydx", "dYdX Chain"),
    # Other L1 / L2 (6)
    "algorand": ChainSpec("algorand", "algorand", "optional", "Note", pattern=_ALGO_RE, description="Algorand"),
    "tezos": ChainSpec("tezos", "tezos", "none", pattern=_XTZ_RE, description="Tezos"),
    "stacks": ChainSpec("stacks", "stacks", "recommended", "Memo", pattern=_STX_RE, description="Stacks"),
    "filecoin": ChainSpec("filecoin", "filecoin", "none", pattern=_FIL_RE, description="Filecoin"),
    "icp": ChainSpec("icp", "icp", "none", pattern=_ICP_RE, description="Internet Computer"),
    "mina": ChainSpec("mina", "mina", "optional", "Memo", pattern=_MINA_RE, description="Mina Protocol"),
    "starknet": ChainSpec("starknet", "starknet", "none", pattern=_STARKNET_RE, description="Starknet"),
    "flow": ChainSpec("flow", "flow", "none", pattern=_FLOW_RE, description="Flow"),
    "multiversx": ChainSpec("multiversx", "multiversx", "none", pattern=_EGLD_RE, description="MultiversX"),
}

CHAIN_ALIASES: dict[str, str] = {
    "btc": "bitcoin",
    "eth": "ethereum",
    "arb": "arbitrum",
    "op": "optimism",
    "matic": "polygon",
    "bnb": "bsc",
    "avax": "avalanche",
    "sol": "solana",
    "trx": "tron",
    "xlm": "stellar",
    "hbar": "hedera",
    "ada": "cardano",
    "dot": "polkadot",
    "ksm": "kusama",
    "atom": "cosmos",
    "osmo": "osmosis",
    "tia": "celestia",
    "inj": "injective",
    "ltc": "litecoin",
    "doge": "dogecoin",
    "bch": "bitcoin-cash",
    "zec": "zcash",
    "xmr": "monero",
    "algo": "algorand",
    "xtz": "tezos",
    "stx": "stacks",
    "fil": "filecoin",
    "egld": "multiversx",
}


def resolve_chain(chain: str) -> str:
    """Normalize a chain name or ticker alias to its canonical key."""
    key = chain.strip().lower()
    return CHAIN_ALIASES.get(key, key)


def list_supported_chains() -> list[dict[str, str | None]]:
    """Return metadata for all supported chains in ``CHAIN_SPECS``."""
    return [
        {
            "chain": spec.chain,
            "family": spec.family,
            "memo_policy": spec.memo_policy,
            "memo_label": spec.memo_label,
            "description": spec.description,
        }
        for spec in CHAIN_SPECS.values()
    ]


def validate_address(chain: str, address: str, memo: str | None = None) -> AddressValidationResult:
    """Validate a cryptocurrency address and check memo/destination-tag requirements."""
    canonical = resolve_chain(chain)
    cleaned = address.strip()
    memo_present = bool(memo and memo.strip())

    spec = CHAIN_SPECS.get(canonical)
    if spec is None:
        return AddressValidationResult(
            chain=canonical,
            family="unknown",
            address=cleaned,
            valid=False,
            memo_policy="none",
            memo_provided=memo_present,
            error=f"Unsupported chain '{chain}'. Call list_supported_chains() for supported networks.",
        )

    matched = bool(spec.pattern and spec.pattern.match(cleaned))
    warnings: list[str] = []

    if matched and spec.family == "evm":
        hex_body = cleaned[2:]
        if hex_body == hex_body.lower() or hex_body == hex_body.upper():
            warnings.append("EVM address is not mixed-case EIP-55 checksummed; verify destination carefully.")

    if matched and spec.memo_policy == "recommended" and not memo_present:
        if spec.chain == "xrp" and cleaned.startswith(("X", "T")):
            pass  # X-addresses encode the destination tag directly.
        else:
            warnings.append(
                f"{spec.chain} often requires a {spec.memo_label or 'memo'} for exchange/custodial deposits."
            )

    return AddressValidationResult(
        chain=spec.chain,
        family=spec.family,
        address=cleaned,
        valid=matched,
        memo_policy=spec.memo_policy,
        memo_label=spec.memo_label,
        memo_provided=memo_present,
        warnings=warnings,
        error=None if matched else f"Address does not match expected {spec.chain} ({spec.family}) format.",
    )
