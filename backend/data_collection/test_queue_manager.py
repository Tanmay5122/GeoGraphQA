from backend.data_collection.queue_manager import QueueManager

queue = QueueManager()

print("Empty:", queue.is_empty())

queue.enqueue("India")
queue.enqueue("China")
queue.enqueue("Russia")

print("Size:", queue.size())
print("Peek:", queue.peek())

print("Dequeue:", queue.dequeue())
print("Dequeue:", queue.dequeue())

print("Remaining:", queue.to_list())

queue.clear()

print("Empty after clear:", queue.is_empty())