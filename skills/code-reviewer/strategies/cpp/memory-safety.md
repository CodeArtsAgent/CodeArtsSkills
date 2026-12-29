<!-- Public edition: local identifiers, paths or packaging details adapted for distribution. -->

## Capability Goals

Determine real memory safety risks based on memory access patterns and language features, and avoid pattern-matching false positives.

---

## Prerequisite Assessment

Obtain:
- Language features: C relies on manual management, C++ has RAII/smart pointers
- Whether safe functions are used (`memcpy_s`/`strncpy` instead of `memcpy`/`strcpy`)
- Memory allocation method: heap/stack/static memory
- Concurrent access in multi-threaded environments
- Input sources: user input/network data/trusted data

---

## Analysis Process

### Step 1 — Identify Memory Operation Points
Locate memory-related operations:
- Allocation: `malloc`, `calloc`, `alloca`, `new`
- Release: `free`, `delete`
- Copy: `memcpy`, `strcpy`, `sprintf`, `operator=`
- Access: array indexing, pointer arithmetic, dereferencing

### Step 2 — Verify Boundary Completeness
- Check whether the buffer size is sufficient to hold the input
- Verify loop boundary conditions
- Confirm strings are null-terminated

### Step 3 — Check Input Constraints
- Whether external input has length/range validation
- Whether the validity of input is trusted
- Whether there are memory size parameters that can be controlled externally

### Step 4 — Analyze Pointer Lifecycle
- Dangling pointer risks
- Returning pointers to stack memory
- Post-release reference checks
- Attempting to access or operate on an object reference whose value is `null` or `undefined`

---

## Risk Pattern Classification

### CAT-0044 Incorrect Memory Allocation
Issues caused by insufficient allocation size or allocation failure.

**Trigger**:
- `malloc`/`calloc` allocated with a size of 0 or a negative value
- Multiplication causing a size overflow: `malloc(n * m)` when n*m exceeds the `size_t` range
- Failure to handle memory allocation returning NULL
- Allocation size not matching actual requirements

**Analysis**:
Trace the size calculation expressions, verify whether multiplication may overflow, check the handling logic for allocation failure, and confirm the allocation size covers all usage scenarios.

---

### CAT-0045 Reliance on Incorrect Memory Layout
Assuming memory is aligned or arranged in a particular way while the actual layout differs from the assumption.

**Trigger**:
- Alignment assumptions (e.g., assuming `int*` is 4-byte aligned)
- Struct padding and cross-platform compatibility issues
- Inconsistent `sizeof` results across different platforms
- Assuming consistent memory layout during serialization/deserialization

**Analysis**:
Verify alignment constraints, check the cross-platform compatibility of struct definitions, and confirm that serialization/deserialization uses explicit byte order rather than memory copying.

---

### CWD-1009 Unrecognized Memory Safety Functions
Using known dangerous functions instead of safe alternatives.

**Trigger**:
- `strcpy`, `strcat`, `sprintf`, etc. do not check boundaries
- `gets` does not limit input length
- `scanf` does not specify field width
- `memcpy` does not validate source and destination sizes

**Analysis**:
Identify all string and memory operation functions, check whether size-limited versions are used, and confirm that parameters correctly validate buffer sizes.

**Safe Alternative Comparison**:
| Unsafe function | Safe alternative |
|-----------|---------|
| `strcpy` | `strcpy_s` / `strncpy` |
| `strcat` | `strcat_s` / `strncat` |
| `sprintf` | `snprintf` / `sprintf_s` |
| `memcpy` | `memcpy_s` |
| `gets` | `fgets` |

---

### CAT-0046 Incorrect Memory Access Length
The length of read/write operations differs from the allocated memory or expectations.

**Trigger**:
- `memcpy`/`memset` length parameter exceeds the destination buffer size
- Array access using the wrong size (e.g., `sizeof(pointer)` instead of `sizeof(array)`)
- Loop boundary errors causing one extra or one missing iteration
- String operations not accounting for the extra byte of the terminator

**Analysis**:
Verify the relationship between all length parameters and their corresponding buffers, check whether array/pointer types cause size calculation errors, and confirm loop boundaries cover all elements without going out of bounds.

---

### CWD-1017 Overlapping Memory Copy
Memory copy operations performed when source and destination buffers overlap.

**Trigger**:
- Using `memcpy` instead of `memmove` to handle overlapping regions
- Self-copy within the same buffer
- Pointer offsets after offsetting overlapping the original address range
- Buffer segment move operations

**Analysis**:
Check `memcpy` calls, confirm whether source and destination memory regions overlap, and verify pointer offset ranges.

---

### CAT-0047 Stack Variable Address Passed Beyond Its Scope
Returning or passing a pointer to a stack variable that is no longer valid.

**Trigger**:
- A function returns the address or reference of a local variable
- Storing a stack variable address in a global variable or heap data structure
- A thread passing a stack variable address to another thread
- Using a pointer to a local variable in an asynchronous callback

**Analysis**:
Trace the memory region the pointer points to (stack/heap/static), verify the pointer's lifecycle, and check the subsequent use of return values and callbacks.

---

### CAT-0048 Freeing Invalid Memory
Freeing memory that was not dynamically allocated or that is not handled correctly.

**Trigger**:
- `free` on stack variables or static variables
- Freeing already freed memory (Double-Free)
- Freeing pointers not allocated by `malloc`/`calloc`
- Freeing partially allocated memory (e.g., pointers to struct fields)
- Freeing wild pointers

**Analysis**:
Trace the pointer's origin, verify whether it comes from a heap allocation function, and check whether code paths exist that free the same memory in multiple places.

---

### CAT-0049 Dereferencing Stale Pointers
Using pointers that point to freed memory.

**Trigger**:
- Use-After-Free: continuing to access memory after release
- Dangling pointers: returning a pointer to an already released stack variable
- Multi-thread races: one thread frees memory while another accesses it
- Continuing to use a pointer not set to NULL after release

**Analysis**:
Verify the control flow after release, check whether the pointer is cleared to NULL, whether there is any use-after-free problem, and confirm the multi-threaded access protection mechanism.

---

### CWD-1027 Memory Not Released After Its Valid Lifetime (Memory Leak)
Allocated memory is not released, causing resource exhaustion.

**Trigger**:
- Missing `free`/`delete` on all execution paths
- Exception handling paths not releasing already allocated memory
- Repeated allocation in loops without release
- Smart pointer circular references (C++)
- Temporary object leaks in long-running programs

**Analysis**:
Trace all allocation paths, verify the release logic of each branch, check exception and error handling, and confirm the cleanup of long-held data structures.

---

### CWD-1028 Array Index Out of Bounds
Accessing array elements with out-of-bounds indices.

**Trigger**:
- Negative index access
- Index exceeding the array size
- Loop boundary errors: `i <= n` instead of `i < n`
- User-input-controlled indices not validated
- Forgetting array empty slots

**Analysis**:
Verify the boundary conditions of array access, check whether the index source is controllable, and confirm loop and iterator correctness.

---

### CWD-1029 Pointer Offset Out of Range
Pointer arithmetic causing the pointer to point outside the valid allocation region.

**Trigger**:
- Pointer addition/subtraction causing access beyond the allocation range
- Calculations between pointers and different arrays
- Multiple offsets without verifying intermediate boundaries
- Pointer arithmetic with `NULL` or invalid pointers

**Analysis**:
Trace the pointer's starting position and offset, verify whether the final pointer remains within the original allocation range, and check pointer type matching.

---

### CWD-1030 Accessing Uninitialized Pointers
Using pointers that are uninitialized or not assigned a valid value.

**Trigger**:
- Pointer variables declared without an initial value and used directly
- Memory allocated by `malloc` whose contents are not initialized
- Local pointer variables not pointing to valid memory
- Pointer fields in structs not initialized
- Pointer variables, variables representing resource descriptors, and BOOL variables must be explicitly initialized when declared

**Analysis**:
Verify all pointer declarations and assignments, check the initialization logic after `malloc`, and confirm pointers point to valid memory before use. Pointer variables, variables representing resource descriptors, and BOOL variables must be explicitly initialized when declared.

---

### CWD-1031 Null Pointer Dereference
Dereferencing a pointer whose value is NULL.

**Trigger**:
- Using the return of `malloc`/`calloc` without checking for NULL
- Not validating whether input parameters are NULL
- A function may return NULL but the caller does not check
- A pointer set to NULL in the data flow but still used later
- Logical misjudgment causing the pointer to remain NULL

**Analysis**:
Trace whether the pointer is checked for NULL, verify all non-assertion checks before dereferencing, and confirm checks after calls to functions that may return NULL.

---

### CWD-1034 Untrusted Pointer Dereference
Dereferencing pointers or indices from untrusted sources.

**Trigger**:

- User input used as array indices or pointer offsets
- Network data containing pointer values or addresses
- Offsets from file parsing used directly
- Raw pointers in deserialized data
- Unvalidated shared memory contents

**Analysis**:
Trace the pointer/index sources, perform validity checks on externally supplied parameters, and confirm range and validity validation before use.

---

### CAT-0050 Pointer Type Cast Errors
Unsafe pointer type casts.

**Trigger**:
- Conversions between types of different sizes (e.g., `int*` to `char*`)
- Bypassing type checks through casts
- Forcing data to be interpreted as another type
- Unsafe union usage causing type confusion
- Misuse of generic `void*` pointers

**Analysis**:
Trace the pointer type conversion chain, verify memory layout compatibility, check serialization/deserialization boundaries, and confirm conversion semantics correctness.

---

### CWD-1040 Incorrect Null Terminator
Strings not correctly terminated with a null byte.

**Trigger**:
- Allocated with `malloc` but forgot to write the terminator
- `memcpy` copying a string without including the terminator
- String operations exceeding the buffer causing truncation
- String concatenation not checking remaining space
- Binary data incorrectly treated as strings

**Analysis**:
Confirm the allocation size includes space for the terminator, verify the boundaries of string operations, and trace string usage after passing.

---

### CWD-1042 Uncontrolled Format Strings
Using user input or untrusted data as format strings.

**Trigger**:
- `printf`/`sprintf` using external input as the format string
- `syslog` directly including user data
- Error messages containing unescaped user content
- Format string attack vulnerabilities

**Analysis**:
Check all formatting function calls, verify whether format string parameters are fixed strings, and confirm external input is used with `%s` rather than embedded directly.

---

### CWD-1043 Container Access Out of Bounds
Accessing containers (STL containers, arrays, etc.) beyond their valid range.

**Trigger**:
- STL container `operator[]` without bounds checking
- `std::vector::at` exceptions not caught
- Continuing to use iterators after they become invalid
- Container operations (insert/erase) causing iterator/reference invalidation
- Incorrect container size assumptions

**Analysis**:
Verify container access methods, check iterator invalidation patterns, and confirm reference validity after container modifications.

---

## Code Analysis Perspectives

### 1. Data Flow Analysis
Trace the propagation chain of data from input to memory operations, and verify the safety constraints at each conversion point.

### 2. Integer Range Analysis
Check whether size calculations, array indices, and loop boundaries prevent overflow.

### 3. Control Flow Analysis
Verify the consistency of memory operations on error paths and exception conditions.

### 4. Pointer Analysis
Trace pointer targets, lifecycle, ownership, and aliasing relationships.

---

## Typical Trigger Conditions

| Risk pattern | High-frequency trigger conditions |
|---------|-------------|
| Buffer overflow | `strcpy`/`sprintf`, user input length not validated |
| Out-of-bounds read | Array index not checked, string not null-terminated |
| Stack overflow | Automatic variable buffers, excessively deep recursion |
| Heap overflow | `malloc` size overflow, write exceeding boundary |
| Dangling pointer | Returning local pointers, freeing stack addresses |
| Use-After-Free | Not set to NULL after release, multi-thread races |
| Double-Free | Repeated release on error paths, unclear ownership |
| Uninitialized memory | Not zeroed after `malloc`, local variables not initialized |
| Integer overflow | `malloc(n*m)` multiplication overflow, user-controllable size |
| Type confusion | Forced pointer casts, union misuse |

---

## Conclusion Template

```
## Conclusion
[Issue exists + severity: High/Medium/Low + risk type]

## Memory Operation Details
- Operation type: [allocate/release/write/read]
- Operation location: [file:line] [function name]
- Memory type: [stack/heap/static]
- Dangerous function: [e.g., strcpy/memcpy, etc.]

## Evidence Chain and Logical Reasoning
1. Code evidence: specific code lines
2. Data flow tracing: from input source to memory operation
3. Boundary verification: size/length checks
4. Vulnerability description: specific memory safety issue

## Real Trigger Conditions
Input conditions, trigger paths, external controllability

## Impact Assessment
| Dimension | Assessment | Notes |
|------|------|------|
| Exploitability | High/Medium/Low | Difficulty for attackers to control |
| Impact scope | High/Medium/Low | Data leakage/code execution/crash |
| Stability | High/Medium/Low | |

## Fix Suggestions
Option 1 + code example
Recommendation: XXX

## Boundaries and Uncertainties
Confirmed facts, uncertain assumptions, suggested investigation points
```

---

## Not an "Execution Logic"

This document is for knowledge reference and structured guidance only; it does not execute code, perform automatic scanning, generate fix scripts, or make final judgments. The model should reason in the context of specific business scenarios rather than perform mechanical matching.

---

## Typical False Positives

Should not be reported:
- Use of safe functions (`memcpy_s`/`strcpy_s`) with correct parameter validation
- Loop boundaries explicitly checked and non-overflowing
- Validated input data (e.g., configuration file with correct format)
- `malloc(0)` or other boundary cases permitted by the standard
- Internal function calls where input has been pre-validated
- Scenarios already ruled out by compiler static analysis

---

## Safe Function Comparison Table

| Unsafe function | Safe alternative | Notes |
|-----------|---------|---------|
| `strcpy` | `strcpy_s` / `strncpy` | Must specify buffer size and validate |
| `sprintf` | `snprintf` / `sprintf_s` | Must specify buffer size |
| `strcat` | `strcat_s` / `strncat` | Must check remaining space |
| `memcpy` | `memcpy_s` | Must check source and destination sizes |
| `gets` | `fgets` | Never use `gets` |
| `scanf` | `fscanf` + length limit | Format string safety check |

---

**Document Version**: v1.0 | **Applicable Languages**: C/C++
