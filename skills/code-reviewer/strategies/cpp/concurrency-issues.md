<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

# C++ Concurrency Issue Analysis Guidance Document

## Capability Goals

Based on the C++ memory model and concurrency features, determine real thread safety risks, identify triggerable race conditions, and distinguish concurrency safety from false-positive scenarios.

---

## Prerequisite Assessment

Obtain:
- **Concurrency model**: `std::thread`, `std::async`, `std::jthread` (C++20), coroutines (C++20), OpenMP, thread pools
- **Memory model**: memory_order semantics, happens-before relationships, sequential consistency
- **Shared resources**: global variables, static members, heap objects, singleton patterns
- **Synchronization mechanisms**:
  - Mutexes: `std::mutex`, `std::recursive_mutex`, `std::shared_mutex` (C++17)
  - Atomic operations: `std::atomic<T>` and its memory order
  - Condition variables: `std::condition_variable`
  - Semaphores: `std::counting_semaphore` (C++20), `std::binary_semaphore` (C++20)
  - Barriers: `std::barrier` (C++20), `std::latch` (C++20)
- **Lock management**: `std::lock_guard`, `std::unique_lock`, `std::scoped_lock` (C++17), `std::shared_lock` (C++17)
- **Thread-safe containers**: none (all C++ standard library containers are not thread-safe and require manual synchronization)
- **Asynchronous operations**: `std::future`, `std::promise`, `std::async`, coroutines

---

## Analysis Process

### Step 1 — Identify Concurrency Patterns

Locate concurrent execution points:
```cpp
// thread creation
std::thread t1(func);
std::jthread t2(func); // C++20, automatic join

// asynchronous task
auto future = std::async(std::launch::async, func);

// coroutine (C++20)
task<int> my_coroutine() {
    co_await some_operation();
    co_return 42;
}

// OpenMP parallelism
#pragma omp parallel for
for (int i = 0; i < n; ++i) { /* ... */ }

// thread pool
ThreadPool pool(4);
pool.enqueue(task);
```

### Step 2 — Trace Shared Resource Access

- **Identify shared state**:
  - Global variables, static member variables
  - Multi-threaded access to heap-allocated objects
  - Singleton pattern instances
  - Objects passed by pointer/reference

```cpp
// shared resource example
int global_counter = 0;              // global variable
static std::vector<int> data;        // static variable

class Service {
    std::map<int, Data> cache_;      // member variable
public:
    void update(int key, Data d) {
        cache_[key] = d;             // potential race
    }
};
```

- **Access pattern analysis**:
  - read-read: usually safe
  - read-write: data race
  - write-write: data race
  - compound operations: `counter++`, check-then-act

### Step 3 — Verify Synchronization Mechanisms

```cpp
// lock coverage check
class BankAccount {
    mutable std::mutex mtx_;
    double balance_;
public:
    void deposit(double amount) {
        std::lock_guard<std::mutex> lock(mtx_); // protects the write operation
        balance_ += amount;
    }

    double getBalance() const {
        std::lock_guard<std::mutex> lock(mtx_); // protects the read operation
        return balance_;
    }
};

// atomic operations
std::atomic<int> counter{0};
counter.fetch_add(1, std::memory_order_relaxed);

// read-write lock (C++17)
std::shared_mutex rw_mutex_;
// read lock
std::shared_lock<std::shared_mutex> read_lock(rw_mutex_);
// write lock
std::unique_lock<std::shared_mutex> write_lock(rw_mutex_);
```

### Step 4 — Detect Race Conditions

- **TOCTOU (Time-of-Check-Time-of-Use)**
- **Data race**: unsynchronized concurrent access (at least one is a write)
- **Deadlock**: circular lock waiting
- **ABA problem**: value reuse in CAS operations
- **Memory order issues**: incorrect `memory_order` causing visibility problems

---

## Risk Pattern Classification

### CAT-0051 Race Condition

The execution behavior of the application depends on the relative timing of threads, resulting in inconsistent state when the order of execution cannot be guaranteed.

**Trigger conditions**:
- Check-then-act patterns not made atomic
- Compound operations not protected: `counter++`, `vector.push_back()`
- Incorrect implementation of double-checked locking (DCL)
- Lazy singleton not correctly synchronized
- Concurrent modification of shared containers

**Typical vulnerability patterns**:

```cpp
// Dangerous: check-then-act race
class Singleton {
    static Singleton* instance_;
public:
    static Singleton* getInstance() {
        if (instance_ == nullptr) {          // check
            instance_ = new Singleton();      // act - race window!
        }
        return instance_;
    }
};

// Dangerous: non-atomic increment
int counter = 0;
void increment() {
    counter++;  // effectively: tmp = counter; tmp++; counter = tmp;
}

// Dangerous: wrongly implemented double-checked locking
static Singleton* instance_ = nullptr;
static std::mutex mtx_;

Singleton* getInstance() {
    if (instance_ == nullptr) {              // first check (no lock)
        std::lock_guard<std::mutex> lock(mtx_);
        if (instance_ == nullptr) {          // second check (with lock)
            instance_ = new Singleton();     // problem: instruction reordering!
        }
    }
    return instance_;
}
// problem: the new operation has three steps: 1) allocate memory 2) construct the object 3) assign the pointer
// instruction reordering may change the order to 1->3->2, and other threads see a non-null but not-yet-constructed object

// Safe: use atomic operations
std::atomic<int> counter{0};
void increment() {
    counter.fetch_add(1, std::memory_order_relaxed);
}

// Safe: Meyers singleton (C++11 thread-safe)
Singleton& getInstance() {
    static Singleton instance;  // C++11 guarantees thread-safe initialization
    return instance;
}

// Safe: correct double-checked locking (using atomic)
static std::atomic<Singleton*> instance_{nullptr};
static std::mutex mtx_;

Singleton* getInstance() {
    Singleton* tmp = instance_.load(std::memory_order_acquire);
    if (tmp == nullptr) {
        std::lock_guard<std::mutex> lock(mtx_);
        tmp = instance_.load(std::memory_order_relaxed);
        if (tmp == nullptr) {
            tmp = new Singleton();
            instance_.store(tmp, std::memory_order_release);
        }
    }
    return tmp;
}
```

**Case: bank transfer race**

```cpp
// dangerous implementation
class Account {
    double balance_;
public:
    bool withdraw(double amount) {
        if (balance_ >= amount) {      // check
            balance_ -= amount;         // act - race!
            return true;
        }
        return false;
    }
};

// scenario: account balance is 100 yuan, two threads simultaneously withdraw 100 yuan
// thread 1: check passes (100 >= 100)
// thread 2: check passes (100 >= 100)
// thread 1: balance = 100 - 100 = 0
// thread 2: balance = 0 - 100 = -100  (wrong!)

// safe implementation
class Account {
    mutable std::mutex mtx_;
    double balance_;
public:
    bool withdraw(double amount) {
        std::lock_guard<std::mutex> lock(mtx_);
        if (balance_ >= amount) {
            balance_ -= amount;
            return true;
        }
        return false;
    }
};
```

**Protective measures**:
- Use a mutex to protect the entire check-act sequence
- Use `std::atomic<T>` to protect simple types
- Use `std::call_once` to ensure execution happens only once
- Use the Meyers singleton or `std::call_once` for singletons
- Avoid manually implementing double-checked locking; prefer standard solutions

---

### CAT-0052 Improper Locking

The way locks are used leads to deadlocks, livelocks, or performance issues.

**Trigger conditions**:
- Inconsistent order of acquiring multiple locks
- Misuse or overuse of recursive locks
- Lock granularity too coarse causing performance bottlenecks
- Lock granularity too fine to protect complete operations
- Calling unknown code (callbacks, virtual functions) while holding a lock

**Typical vulnerability patterns**:

```cpp
// Dangerous: inconsistent lock order causing deadlock
std::mutex mtx_a, mtx_b;

// thread 1
void thread1_func() {
    std::lock_guard<std::mutex> lock_a(mtx_a);
    // ... some operations ...
    std::lock_guard<std::mutex> lock_b(mtx_b);  // AB order
    // critical section
}

// thread 2
void thread2_func() {
    std::lock_guard<std::mutex> lock_b(mtx_b);
    // ... some operations ...
    std::lock_guard<std::mutex> lock_a(mtx_a);  // BA order - deadlock!
    // critical section
}

// Dangerous: calling a callback while holding a lock
class EventManager {
    std::mutex mtx_;
    std::function<void()> callback_;
public:
    void trigger() {
        std::lock_guard<std::mutex> lock(mtx_);
        if (callback_) {
            callback_();  // the callback may try to acquire other locks, causing deadlock
        }
    }
};

// Dangerous: lock granularity too coarse
class DataProcessor {
    std::mutex mtx_;
    std::vector<int> data_;
public:
    void processAll() {
        std::lock_guard<std::mutex> lock(mtx_);
        // hold the lock for a long time
        for (auto& item : data_) {
            expensiveComputation(item);     // CPU-intensive
        }
        slowNetworkCall();                  // IO operation
        writeToDatabase();                  // blocking operation
    }
};

// Safe: use std::scoped_lock to avoid deadlock (C++17)
void safe_transfer() {
    std::scoped_lock lock(mtx_a, mtx_b);  // atomically acquire multiple locks, avoiding deadlock
    // critical section
}

// Safe: manual ordered locking (C++11)
void safe_manual() {
    std::unique_lock<std::mutex> lock_a(mtx_a, std::defer_lock);
    std::unique_lock<std::mutex> lock_b(mtx_b, std::defer_lock);
    std::lock(lock_a, lock_b);  // acquire simultaneously, avoiding deadlock
    // critical section
}

// Safe: narrow the lock scope
class DataProcessor {
    std::mutex mtx_;
    std::vector<int> data_;
public:
    void processAll() {
        std::vector<int> local_copy;
        {
            std::lock_guard<std::mutex> lock(mtx_);
            local_copy = data_;  // fast copy
        }
        // perform time-consuming operations after releasing the lock
        for (auto& item : local_copy) {
            expensiveComputation(item);
        }
    }
};
```

**Case: transfer deadlock**

```cpp
// dangerous implementation
class BankAccount {
    mutable std::mutex mtx_;
    double balance_;
public:
    void transfer(BankAccount& target, double amount) {
        std::lock_guard<std::mutex> lock1(mtx_);           // lock the source account
        std::lock_guard<std::mutex> lock2(target.mtx_);    // lock the target account

        if (balance_ >= amount) {
            balance_ -= amount;
            target.balance_ += amount;
        }
    }
};

// deadlock scenario:
// thread 1: account_a.transfer(account_b, 100)  lock order: a -> b
// thread 2: account_b.transfer(account_a, 50)   lock order: b -> a
// result: circular waiting, deadlock!

// safe implementation: use a unified lock order
class BankAccount {
    mutable std::mutex mtx_;
    double balance_;
    const int account_id_;  // used to determine the lock order
public:
    void transfer(BankAccount& target, double amount) {
        // acquire locks in account ID order
        BankAccount& first = (account_id_ < target.account_id_) ? *this : target;
        BankAccount& second = (account_id_ < target.account_id_) ? target : *this;

        std::scoped_lock lock(first.mtx_, second.mtx_);

        if (balance_ >= amount) {
            balance_ -= amount;
            target.balance_ += amount;
        }
    }
};
```

**Protective measures**:
- Establish a global lock order and strictly follow it
- Use `std::scoped_lock` to acquire multiple locks simultaneously (C++17)
- Use the `std::lock` function to lock multiple mutexes simultaneously
- Use `try_lock` with a timeout to avoid deadlocks
- Narrow the lock scope, protecting only the necessary critical section
- Avoid calling external code or virtual functions while holding a lock
- Use read-write locks (`std::shared_mutex`) to optimize read-heavy, write-light scenarios

---

### CWD-1130 Missing Synchronization

Access to shared resources lacks the necessary synchronization mechanisms, leading to data races or inconsistent state.

**Trigger conditions**:
- Reads and writes of shared variables without locking
- Lazy initialization without synchronization
- Mistakenly assuming certain operations are atomic (such as pointer assignment on some platforms)
- Incorrect use of `volatile` (does not guarantee atomicity or synchronization)
- Concurrent access to STL containers without protection

**Typical vulnerability patterns**:

```cpp
// Dangerous: shared variable not synchronized
class Counter {
    int count_ = 0;  // non-atomic variable
public:
    void increment() { count_++; }      // data race!
    int get() const { return count_; }  // data race!
};

// Dangerous: concurrent container modification
std::vector<int> shared_vec;

void thread1() {
    shared_vec.push_back(1);  // not synchronized
}
void thread2() {
    shared_vec.push_back(2);  // data race, may crash
}

// Dangerous: volatile does not guarantee thread safety
volatile int counter = 0;
void increment() {
    counter++;  // still a data race! volatile does not guarantee atomicity
}

// Dangerous: lazy initialization not synchronized (before C++11)
class Resource {
    static Resource* instance_;
public:
    static Resource* get() {
        if (!instance_) {              // race condition
            instance_ = new Resource();
        }
        return instance_;
    }
};

// Safe: use atomic variables
class Counter {
    std::atomic<int> count_{0};
public:
    void increment() { count_.fetch_add(1); }
    int get() const { return count_.load(); }
};

// Safe: use a mutex to protect the container
std::vector<int> shared_vec;
std::mutex vec_mutex;

void thread_func(int value) {
    std::lock_guard<std::mutex> lock(vec_mutex);
    shared_vec.push_back(value);
}

// Safe: use thread-safe initialization
class Resource {
public:
    static Resource& get() {
        static Resource instance;  // C++11 guarantees thread safety
        return instance;
    }
};

// or use std::call_once
std::once_flag init_flag;
Resource* instance_ = nullptr;

Resource* get() {
    std::call_once(init_flag, []() {
        instance_ = new Resource();
    });
    return instance_;
}
```

**Case: configuration manager**

```cpp
// dangerous implementation
class ConfigManager {
    std::map<std::string, std::string> config_;
    bool loaded_ = false;
public:
    void load() {
        if (!loaded_) {                    // race condition
            // load configuration from file
            config_ = loadFromFile();
            loaded_ = true;                // data race
        }
    }

    std::string get(const std::string& key) {
        return config_[key];               // data race
    }
};

// problem: multiple threads calling load() may load repeatedly
// problem: concurrent execution of get() and load() causes map corruption

// safe implementation
class ConfigManager {
    std::map<std::string, std::string> config_;
    mutable std::shared_mutex rw_mutex_;   // read-write lock
    std::once_flag load_flag_;

    void doLoad() {
        config_ = loadFromFile();
    }

public:
    void load() {
        std::call_once(load_flag_, &ConfigManager::doLoad, this);
    }

    std::string get(const std::string& key) const {
        std::shared_lock<std::shared_mutex> lock(rw_mutex_);  // read lock
        auto it = config_.find(key);
        return it != config_.end() ? it->second : "";
    }

    void set(const std::string& key, const std::string& value) {
        std::unique_lock<std::shared_mutex> lock(rw_mutex_);  // write lock
        config_[key] = value;
    }
};
```

**Protective measures**:
- Add appropriate synchronization to all shared variable accesses
- Use `std::atomic<T>` to protect simple types
- Use mutexes to protect complex data structures
- Do not rely on `volatile` for thread synchronization
- Use `std::call_once` to ensure initialization happens only once
- Use immutable objects to avoid synchronization issues
- Prefer the Meyers singleton pattern

---

### CWD-1132 Unsynchronized Access to Shared Data in a Multithreaded Context

Accessing shared data in a multithreaded environment without proper synchronization, leading to data races or inconsistency.

**Trigger conditions**:
- Concurrent access to STL containers (no STL container is thread-safe)
- Iterator invalidation: one thread iterates while another modifies
- Concurrent operations on smart pointers
- Object lifecycle management issues

**Typical vulnerability patterns**:

```cpp
// Dangerous: concurrent container read/write
std::vector<int> data;

void reader() {
    for (int val : data) {      // iterator may be invalidated
        process(val);
    }
}

void writer() {
    data.push_back(42);         // may cause reallocation and iterator invalidation
}

// Dangerous: misunderstanding of shared_ptr thread safety
std::shared_ptr<Data> global_ptr = std::make_shared<Data>();

void thread1() {
    global_ptr = std::make_shared<Data>();  // data race!
    // the control block of shared_ptr is thread-safe, but assignment of the pointer itself is not
}

void thread2() {
    auto local = global_ptr;                // data race!
}

// Dangerous: concurrent map access
std::map<int, std::string> cache;

void update(int key, const std::string& value) {
    cache[key] = value;         // operator[] is not thread-safe
}

std::string query(int key) {
    return cache[key];          // data race
}

// Safe: protect container access
std::vector<int> data;
std::mutex data_mutex;

void reader() {
    std::lock_guard<std::mutex> lock(data_mutex);
    for (int val : data) {
        process(val);
    }
}

void writer() {
    std::lock_guard<std::mutex> lock(data_mutex);
    data.push_back(42);
}

// Safe: protect shared_ptr assignment
std::shared_ptr<Data> global_ptr = std::make_shared<Data>();
std::mutex ptr_mutex;

void thread1() {
    auto new_ptr = std::make_shared<Data>();
    std::lock_guard<std::mutex> lock(ptr_mutex);
    global_ptr = new_ptr;
}

void thread2() {
    std::lock_guard<std::mutex> lock(ptr_mutex);
    auto local = global_ptr;
}

// or use atomic<shared_ptr> (C++20)
std::atomic<std::shared_ptr<Data>> global_ptr = std::make_shared<Data>();

void thread1() {
    global_ptr.store(std::make_shared<Data>());
}

void thread2() {
    auto local = global_ptr.load();
}
```

**Case: producer-consumer queue**

```cpp
// dangerous implementation
std::queue<Task> task_queue;

void producer() {
    Task task = createTask();
    task_queue.push(task);      // data race
}

void consumer() {
    if (!task_queue.empty()) {  // check
        Task task = task_queue.front();  // act - TOCTOU race!
        task_queue.pop();
        process(task);
    }
}

// safe implementation: use a mutex and condition variable
std::queue<Task> task_queue;
std::mutex queue_mutex;
std::condition_variable cv;

void producer() {
    Task task = createTask();
    {
        std::lock_guard<std::mutex> lock(queue_mutex);
        task_queue.push(task);
    }
    cv.notify_one();
}

void consumer() {
    std::unique_lock<std::mutex> lock(queue_mutex);
    cv.wait(lock, []{ return !task_queue.empty(); });

    Task task = task_queue.front();
    task_queue.pop();
    lock.unlock();  // release the lock as early as possible

    process(task);
}

// safer: encapsulated as a thread-safe queue
template<typename T>
class ThreadSafeQueue {
    std::queue<T> queue_;
    mutable std::mutex mtx_;
    std::condition_variable cv_;
public:
    void push(T value) {
        {
            std::lock_guard<std::mutex> lock(mtx_);
            queue_.push(std::move(value));
        }
        cv_.notify_one();
    }

    bool try_pop(T& value) {
        std::lock_guard<std::mutex> lock(mtx_);
        if (queue_.empty()) return false;
        value = std::move(queue_.front());
        queue_.pop();
        return true;
    }

    void wait_and_pop(T& value) {
        std::unique_lock<std::mutex> lock(mtx_);
        cv_.wait(lock, [this]{ return !queue_.empty(); });
        value = std::move(queue_.front());
        queue_.pop();
    }
};
```

**Protective measures**:
- All concurrent access to STL containers requires external synchronization
- Use a mutex to protect the complete operation sequence on a container
- Use condition variables to implement waiting mechanisms
- Encapsulate thread-safe container classes
- Note that the pointer of `shared_ptr` itself is not thread-safe
- Use `std::atomic<std::shared_ptr<T>>` (C++20)

---

### CWD-1134 Incorrect Synchronization

Synchronization mechanisms used improperly still fail to guarantee thread safety.

**Trigger conditions**:
- Incorrect lock scope
- Incorrect memory order (memory_order)
- Non-atomic operations on atomic variables
- Forgetting to lock all access paths
- Improper use of RAII lock managers

**Typical vulnerability patterns**:

```cpp
// Dangerous: lock scope too small
class BankAccount {
    std::mutex mtx_;
    double balance_;
public:
    void transfer(BankAccount& target, double amount) {
        {
            std::lock_guard<std::mutex> lock(mtx_);
            balance_ -= amount;
        }  // lock released too early

        // intermediate state: money deducted but not deposited

        {
            std::lock_guard<std::mutex> lock(target.mtx_);
            target.balance_ += amount;
        }
        // not an atomic operation; inconsistency may occur
    }
};

// Dangerous: incorrect memory order
std::atomic<bool> ready{false};
int data = 0;

void producer() {
    data = 42;
    ready.store(true, std::memory_order_relaxed);  // wrong! may be reordered
}

void consumer() {
    while (!ready.load(std::memory_order_relaxed));
    assert(data == 42);  // may fail!
}

// Dangerous: non-atomic operations on atomic variables
std::atomic<int> counter{0};

void increment() {
    int old = counter.load();
    counter.store(old + 1);     // not atomic! should use fetch_add
}

// Dangerous: temporary lock object
void bad_lock() {
    std::lock_guard<std::mutex>(mtx_);  // temporary object, destroyed immediately!
    // no lock protection here
    shared_data++;
}

// Safe: correct lock scope
class BankAccount {
    std::mutex mtx_;
    double balance_;
public:
    void transfer(BankAccount& target, double amount) {
        std::scoped_lock lock(mtx_, target.mtx_);  // lock simultaneously
        if (balance_ >= amount) {
            balance_ -= amount;
            target.balance_ += amount;
        }
    }
};

// Safe: correct memory order
std::atomic<bool> ready{false};
int data = 0;

void producer() {
    data = 42;
    ready.store(true, std::memory_order_release);  // establishes happens-before
}

void consumer() {
    while (!ready.load(std::memory_order_acquire));
    assert(data == 42);  // guaranteed correct
}

// Safe: atomic operations
std::atomic<int> counter{0};

void increment() {
    counter.fetch_add(1, std::memory_order_relaxed);
}

// Safe: correct RAII usage
void good_lock() {
    std::lock_guard<std::mutex> lock(mtx_);  // named object
    shared_data++;
}
```

**Case: double buffering**

```cpp
// dangerous implementation
class DoubleBuffer {
    std::vector<int> buffers_[2];
    std::atomic<int> current_{0};

public:
    void write(const std::vector<int>& data) {
        int next = 1 - current_.load(std::memory_order_relaxed);
        buffers_[next] = data;              // write to the standby buffer
        current_.store(next, std::memory_order_relaxed);  // switch - problem!
    }

    std::vector<int> read() {
        int idx = current_.load(std::memory_order_relaxed);
        return buffers_[idx];               // may read incomplete data
    }
};

// problem: memory_order_relaxed does not guarantee the switch happens only after the write completes

// safe implementation
class DoubleBuffer {
    std::vector<int> buffers_[2];
    std::atomic<int> current_{0};

public:
    void write(const std::vector<int>& data) {
        int next = 1 - current_.load(std::memory_order_relaxed);
        buffers_[next] = data;
        // release guarantees the data write happens-before the index update
        current_.store(next, std::memory_order_release);
    }

    std::vector<int> read() {
        // acquire guarantees reading the index happens-before reading the data
        int idx = current_.load(std::memory_order_acquire);
        return buffers_[idx];
    }
};
```

**Protective measures**:
- Ensure locks cover the complete critical section
- Use memory orders correctly: acquire-release semantics
- Use atomic operations on atomic variables; do not load and then store
- Use named RAII lock managers to avoid temporary objects
- Understand the meaning and usage scenarios of `std::memory_order`
- Use `std::scoped_lock` to acquire multiple locks simultaneously

---

### CWD-1135 Missing Timeout When Synchronously Accessing Remote Resources

No timeout is set when synchronously accessing blocking operations, which may cause threads to block indefinitely.

**Trigger conditions**:
- Mutex acquisition with no timeout: `mutex.lock()` may wait indefinitely
- Condition variable wait with no timeout: `cv.wait()`
- `future.get()` with no timeout
- Network IO operations with no timeout
- File IO may block

**Typical vulnerability patterns**:

```cpp
// Dangerous: mutex with no timeout
std::mutex mtx;

void thread_func() {
    mtx.lock();         // if the lock is held, wait indefinitely
    // critical section
    mtx.unlock();
}

// Dangerous: condition variable with no timeout
std::mutex mtx;
std::condition_variable cv;
bool ready = false;

void waiter() {
    std::unique_lock<std::mutex> lock(mtx);
    cv.wait(lock, []{ return ready; });  // if never ready, wait indefinitely
    // ...
}

// Dangerous: future with no timeout
auto future = std::async(std::launch::async, long_running_task);
auto result = future.get();  // may block indefinitely

// Dangerous: network socket with no timeout
int sock = socket(AF_INET, SOCK_STREAM, 0);
connect(sock, ...);     // may block for a long time
recv(sock, buffer, size, 0);  // may block indefinitely

// Safe: use timed_lock
std::timed_mutex mtx;

void thread_func() {
    if (mtx.try_lock_for(std::chrono::seconds(30))) {
        // critical section
        mtx.unlock();
    } else {
        // handle timeout
        std::cerr << "Failed to acquire lock within 30s" << std::endl;
    }
}

// Safe: condition variable with timeout
void waiter() {
    std::unique_lock<std::mutex> lock(mtx);
    if (cv.wait_for(lock, std::chrono::seconds(60), []{ return ready; })) {
        // ready is true
    } else {
        // timeout
        std::cerr << "Timeout waiting for condition" << std::endl;
    }
}

// Safe: future with timeout
auto future = std::async(std::launch::async, long_running_task);
if (future.wait_for(std::chrono::seconds(30)) == std::future_status::ready) {
    auto result = future.get();
} else {
    std::cerr << "Task timeout" << std::endl;
}

// Safe: socket with timeout
int sock = socket(AF_INET, SOCK_STREAM, 0);
struct timeval timeout;
timeout.tv_sec = 30;
timeout.tv_usec = 0;
setsockopt(sock, SOL_SOCKET, SO_RCVTIMEO, &timeout, sizeof(timeout));
setsockopt(sock, SOL_SOCKET, SO_SNDTIMEO, &timeout, sizeof(timeout));
```

**Case: task scheduler**

```cpp
// dangerous implementation
class TaskScheduler {
    std::queue<Task> tasks_;
    std::mutex mtx_;
    std::condition_variable cv_;

public:
    void worker() {
        while (true) {
            std::unique_lock<std::mutex> lock(mtx_);
            cv_.wait(lock, [this]{ return !tasks_.empty(); });
            // problem: if there are never any tasks, the thread blocks indefinitely

            Task task = tasks_.front();
            tasks_.pop();
            lock.unlock();

            task.execute();
        }
    }
};

// safe implementation
class TaskScheduler {
    std::queue<Task> tasks_;
    std::mutex mtx_;
    std::condition_variable cv_;
    std::atomic<bool> stop_{false};

public:
    void worker() {
        while (!stop_) {
            std::unique_lock<std::mutex> lock(mtx_);

            // wait for a task or timeout
            if (cv_.wait_for(lock, std::chrono::seconds(60),
                            [this]{ return !tasks_.empty() || stop_; })) {
                if (stop_) break;

                Task task = tasks_.front();
                tasks_.pop();
                lock.unlock();

                task.execute();
            } else {
                // timeout; can perform cleanup or heartbeat
                lock.unlock();
                heartbeat();
            }
        }
    }

    void shutdown() {
        stop_ = true;
        cv_.notify_all();
    }
};
```

**Protective measures**:
- Use `std::timed_mutex` and `try_lock_for/try_lock_until`
- Use `wait_for/wait_until` for condition variables to set timeouts
- Use `wait_for/wait_until` for `std::future` to check status
- Set `SO_RCVTIMEO/SO_SNDTIMEO` on network sockets
- Set reasonable timeouts for blocking operations
- Provide graceful shutdown mechanisms to avoid threads blocking indefinitely

---

### CWD-1137 Using Non-Reentrant Functions in Concurrent Contexts

Calling non-reentrant functions in signal handlers or asynchronous contexts may cause data corruption or deadlocks.

**Trigger conditions**:
- Calling non-async-signal-safe functions in signal handlers
- Using mutexes in signal handlers
- Allocating/releasing memory in signal handlers
- Calling C++ standard library functions in signal handlers
- Using non-reentrant functions in interrupt handling

**Typical vulnerability patterns**:

```cpp
// Dangerous: using printf in a signal handler
#include <csignal>
#include <cstdio>

void signal_handler(int sig) {
    printf("Signal %d received\n", sig);  // not async-signal-safe!
    // printf uses locks internally and may deadlock
}

int main() {
    signal(SIGINT, signal_handler);
    while (true) {
        printf("Main loop\n");  // if the signal fires here...
    }
}

// Dangerous: using malloc in a signal handler
void signal_handler(int sig) {
    char* buffer = new char[1024];  // new/malloc are not reentrant!
    // ...
    delete[] buffer;
}

// Dangerous: using a mutex in a signal handler
std::mutex global_mutex;

void signal_handler(int sig) {
    std::lock_guard<std::mutex> lock(global_mutex);  // may deadlock!
    // ...
}

// Dangerous: signal handler modifying global state
int global_counter = 0;

void signal_handler(int sig) {
    global_counter++;  // data race!
}

// Safe: use async-signal-safe functions
#include <unistd.h>

void signal_handler(int sig) {
    const char msg[] = "Signal received\n";
    write(STDOUT_FILENO, msg, sizeof(msg) - 1);  // write is async-signal-safe
}

// Safe: use atomic variables
#include <atomic>

std::atomic<int> global_counter{0};

void signal_handler(int sig) {
    global_counter.fetch_add(1, std::memory_order_relaxed);
}

// Safe: only set a flag; handle it in the main loop
volatile sig_atomic_t signal_received = 0;

void signal_handler(int sig) {
    signal_received = 1;  // sig_atomic_t guarantees atomic access
}

int main() {
    signal(SIGINT, signal_handler);
    while (true) {
        if (signal_received) {
            signal_received = 0;
            handle_signal();  // handled in the main loop
        }
        // normal work
    }
}
```

**Case: SIGALRM timer**

```cpp
// dangerous implementation
#include <csignal>
#include <iostream>
#include <vector>

std::vector<std::string> log_buffer;

void alarm_handler(int sig) {
    // multiple problems:
    log_buffer.push_back("Alarm triggered");  // vector is not thread-safe
    std::cout << "Alarm!" << std::endl;       // cout uses locks and may deadlock
}

// safe implementation: the signal handler only sets a flag
#include <csignal>
#include <atomic>
#include <iostream>

std::atomic<bool> alarm_triggered{false};

void alarm_handler(int sig) {
    alarm_triggered.store(true, std::memory_order_release);
}

void main_loop() {
    signal(SIGALRM, alarm_handler);
    alarm(5);  // fires after 5 seconds

    while (true) {
        if (alarm_triggered.exchange(false, std::memory_order_acquire)) {
            // safely handled in the main thread
            std::cout << "Processing alarm" << std::endl;
            // perform the required operations
            alarm(5);  // re-arm
        }

        // normal work
        do_work();
    }
}
```

**C++ async-signal-safe functions (POSIX)**:
- `write()`, `read()`, `_exit()`
- `signal()`, `sigaction()`, `kill()`, `raise()`
- `sleep()`, `pause()`
- Atomic operations: `std::atomic<T>`, `volatile sig_atomic_t`

**Prohibited in signal handlers**:
- `printf`, `std::cout`, `std::cerr`
- `malloc`, `free`, `new`, `delete`
- `std::mutex`, `std::lock_guard`
- Most C++ standard library functions
- Non-thread-safe POSIX functions

**Protective measures**:
- Signal handlers should only set a `volatile sig_atomic_t` flag or an atomic variable
- Actual processing should happen in the main loop or a dedicated thread
- Use `write()` instead of `printf()`
- Avoid allocating memory in signal handlers
- Avoid using locks in signal handlers
- Consider using `signalfd` or other modern mechanisms instead of traditional signals

---

## C++ Memory Model Key Points

### Memory Order Semantics

```cpp
// Relaxed: no synchronization, only guarantees atomicity
std::atomic<int> counter{0};
counter.fetch_add(1, std::memory_order_relaxed);

// Acquire-Release: establishes happens-before relationships
std::atomic<bool> ready{false};
int data = 0;

// Producer
data = 42;
ready.store(true, std::memory_order_release);  // release semantics

// Consumer
while (!ready.load(std::memory_order_acquire));  // acquire semantics
assert(data == 42);  // guaranteed to see the modification of data

// Sequential Consistency: global order (default, highest cost)
std::atomic<int> x{0}, y{0};
x.store(1, std::memory_order_seq_cst);
int r = y.load(std::memory_order_seq_cst);
```

### Common Memory Order Usage

| Scenario | Recommended memory order |
|------|-----------|
| Simple counters | `memory_order_relaxed` |
| Flag synchronization | `memory_order_acquire/release` |
| Publish-subscribe | `memory_order_release/acquire` |
| Requires global order | `memory_order_seq_cst` |

---

## Typical Trigger Conditions Summary

| Concurrency type | High-frequency trigger conditions |
|---------|------------|
| Race condition | check-then-act, compound operations, double-checked locking, lazy singleton |
| Improper locking | Inconsistent lock order, nested locks, calling callbacks while holding locks, improper granularity |
| Missing synchronization | Concurrent STL containers, unprotected shared variables, lazy initialization, volatile misuse |
| Unsynchronized access | Container iterator invalidation, shared_ptr concurrency, concurrent map access |
| Incorrect synchronization | Incorrect memory order, incorrect lock scope, non-atomic operations on atomic variables |
| No timeout set | mutex.lock(), cv.wait(), future.get(), network IO |
| Non-reentrant functions | printf/malloc/locks in signal handlers, modifying global state |

---

## Conclusion Template

```
## Conclusion
[Issue exists + severity: High/Medium/Low + concurrency type]

## Concurrency Context and Shared Resources
- Concurrency type: [data race/deadlock/atomicity violation/memory order error]
- Issue location: [file:line] [function name]
- Shared resources: [variable/container/object]
- Memory model: [memory_order usage/happens-before relationship]
- Data flow: [detailed data flow and execution path analysis]

## Evidence Chain and Logical Reasoning
1. Code evidence: specific code segments and concurrent access patterns
2. Concurrency analysis: thread interleaving scenarios and possible execution sequences
3. Vulnerability description: specific concurrency safety issue
4. Reasoning: analysis from the perspective of the C++ memory model

## Real Trigger Conditions
1. Thread scheduling: [specific scheduling scenario]
2. Execution sequence: [instruction sequence that causes the issue]
3. Exploitability: [High/Medium/Low]

## Impact Assessment
| Dimension | Assessment | Notes |
|------|------|------|
| Exploitability | High/Medium/Low | Trigger difficulty |
| Impact scope | High/Medium/Low | Data corruption/crash/deadlock |
| Stability | High/Medium/Low | Impact on system reliability |
| Performance | High/Medium/Low | Degree of performance degradation |

## Fix Suggestions
### Option 1: [Recommended option]
```cpp
// fix code
```
**Pros**: ...
**Cons**: ...

### Option 2: [Alternative option]
```cpp
// fix code
```
**Pros**: ...
**Cons**: ...

**Recommendation**: Option X, because...

## Boundaries and Uncertainties
- Confirmed facts: ...
- Assumptions to verify: ...
- Suggested investigation: ...
```

---

## Not an "Execution Logic" Statement

This document is for knowledge reference and analysis guidance only; it does not execute code, perform automatic scanning, or make final judgments. Comprehensive judgment should be made in the context of specific business scenarios, performance requirements, and maintainability.

---

## Typical False Positives

**Should not be reported**:
- Correct atomic operations using `std::atomic<T>`
- Shared resources correctly protected by mutexes
- Meyers singleton pattern (C++11 guarantees thread safety)
- Initialization using `std::call_once`
- Variables accessed only in a single-threaded context
- Immutable objects (const data members)
- Thread-local storage (`thread_local`)
- Multi-lock acquisition correctly using `std::scoped_lock`
- Atomic operations correctly using acquire-release semantics
- Code that correctly manages locks using RAII

---

## C++ Concurrency Tool Quick Reference

### C++11
- `std::thread`, `std::mutex`, `std::atomic<T>`
- `std::lock_guard`, `std::unique_lock`
- `std::condition_variable`, `std::future/promise`

### C++14
- `std::shared_timed_mutex`

### C++17
- `std::scoped_lock` (multi-lock RAII)
- `std::shared_mutex` (read-write lock)

### C++20
- `std::jthread` (automatic join)
- `std::counting_semaphore`, `std::binary_semaphore`
- `std::latch`, `std::barrier`
- `std::atomic<std::shared_ptr<T>>`
- Coroutines

---

**Document Version**: v1.0
**Applicable Languages**: C++11/14/17/20
**Last Updated**: 2025-01
