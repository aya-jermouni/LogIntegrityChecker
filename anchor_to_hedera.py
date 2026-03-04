import hashlib
import os
from hedera import (
    Client,
    AccountId,
    PrivateKey,
    TopicCreateTransaction,
    TopicMessageSubmitTransaction,
    TopicId
)
from hedera import TopicMessageSubmitTransaction


# HASH FUNCTION
def hash_file(filename):
    with open(filename, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


# HEDERA AUTHENTICATION

account_id = os.getenv("HEDERA_ACCOUNT_ID")
private_key = os.getenv("HEDERA_PRIVATE_KEY")

if private_key.startswith("0x"):
    private_key = private_key[2:]

client = Client.forTestnet()

client.setOperator(
    AccountId.fromString(account_id),
    PrivateKey.fromStringECDSA(private_key)
)


# CREATE OR LOAD TOPIC

topic_file = "topic_id.txt"

if os.path.exists(topic_file):

    with open(topic_file, "r") as f:
        topic_id = TopicId.fromString(f.read().strip())

    print("Using existing topic:", topic_id)

else:

    print("Creating new Hedera topic...")

    tx = TopicCreateTransaction().execute(client)
    receipt = tx.getReceipt(client)
    topic_id = receipt.topicId

    with open(topic_file, "w") as f:
        f.write(topic_id.toString())

    print("Topic created:", topic_id.toString())


# HASH VERIFICATION HISTORY

daily_hash = hash_file("verification_history.log")

print("Daily hash:", daily_hash)


# SEND HASH TO HEDERA

message = daily_hash.encode()

message = daily_hash.encode()

success = False

for attempt in range(3):
    try:

        submit_tx = (
            TopicMessageSubmitTransaction()
            .setTopicId(topic_id)
            .setMessage(message)
            .setTransactionMemo("Daily log integrity hash")
            .setMaxTransactionFee(2)
            .execute(client)
        )

        receipt = submit_tx.getReceipt(client)

        print("Hash anchored to Hedera successfully")
        print("Transaction ID:", submit_tx.transactionId)

        success = True
        break

    except Exception as e:
        print(f"Attempt {attempt+1} failed:", e)

if not success:
    print("Failed to anchor hash after multiple attempts")