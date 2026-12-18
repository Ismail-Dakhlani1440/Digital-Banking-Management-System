from app.modules.transactions.models import Retrait, Transaction, Virement
from app.modules.transactions.schemas import TransactionResponse


def to_transaction_response(transaction: Transaction) -> TransactionResponse:
    match transaction:
        case Virement():
            source, destination = transaction.id_compte_source, transaction.id_compte_destination
        case Retrait():
            source, destination = transaction.id_compte, None
        case _:
            source, destination = None, transaction.id_compte
    return TransactionResponse(
        id=transaction.id,
        type=transaction.type,
        montant=transaction.montant,
        date=transaction.date,
        motif=transaction.motif,
        id_compte_source=source,
        id_compte_destination=destination,
    )
