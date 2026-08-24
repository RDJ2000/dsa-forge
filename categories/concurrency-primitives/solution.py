def solve(capacity, schedule):
    # A bounded buffer (producer-consumer) driven by an explicit interleaving
    # instead of real threads, so the run is deterministic and replayable.
    # "P" = producer tries to add, "C" = consumer tries to take.
    # A blocked operation is the whole point: it is what a condition variable
    # would wait on in a real implementation.
    buffer = Deque()
    log = Array()
    produced = 0
    for i in range(len(schedule)):
        action = schedule.get(i)
        if action == "P":
            if len(buffer) == capacity:
                log.append("block-full")
                Counter.mark("producer blocked - buffer full, this is where it would wait()")
            else:
                buffer.push_back(produced)
                produced += 1
                log.append("produced")
        else:
            if buffer.empty():
                log.append("block-empty")
                Counter.mark("consumer blocked - buffer empty, this is where it would wait()")
            else:
                buffer.pop_front()
                log.append("consumed")
    return log
