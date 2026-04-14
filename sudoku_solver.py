import copy
from collections import deque

# globals to keep track of our backtrack stats for the report
calls = 0
failures = 0

def get_neighbors():
    # builds a dictionary where each cell points to all its connected cells
    # (same row, same col, and same 3x3 grid)
    neighbors = {}
    for r in range(9):
        for c in range(9):
            n = set()

            # check row
            for i in range(9):
                if i != c:
                    n.add((r, i))

            # check column
            for i in range(9):
                if i != r:
                    n.add((i, c))

            # check the 3x3 block
            br = (r // 3) * 3
            bc = (c // 3) * 3
            for i in range(3):
                for j in range(3):
                    if (br + i, bc + j) != (r, c):
                        n.add((br + i, bc + j))

            neighbors[(r, c)] = list(n)
    return neighbors

def load_board(filename):
    # reads the txt file and sets up the initial domains.
    # 0 gets a full 1-9 list, predefined numbers just get themselves.
    domains = {}
    try:
        with open(filename, 'r') as file:
            lines = [line.strip() for line in file.readlines() if line.strip()]

            if len(lines) != 9:
                print("Error: " + filename + " does not have exactly 9 lines.")
                return None

            for r in range(9):
                if len(lines[r]) != 9:
                    print("Error: Row " + str(r) + " in " + filename + " does not have 9 digits.")
                    return None

                for c in range(9):
                    val = int(lines[r][c])
                    if val == 0:
                        domains[(r, c)] = [1, 2, 3, 4, 5, 6, 7, 8, 9]
                    else:
                        domains[(r, c)] = [val]
        return domains
    except FileNotFoundError:
        print("File not found: " + filename)
        return None

def revise(domains, xi, xj):
    # checks if we need to remove a value from xi's domain
    # it gets removed if xj doesn't have any valid options left to support it
    revised = False
    for x in list(domains[xi]):
        satisfies = False
        for y in domains[xj]:
            if x != y:
                satisfies = True
                break
        if not satisfies:
            domains[xi].remove(x)
            revised = True
    return revised

def ac3(domains, neighbors):
    # run arc consistency to shrink down the domains before we start guessing
    queue = deque()
    for xi in domains:
        for xj in neighbors[xi]:
            queue.append((xi, xj))

    while queue:
        xi, xj = queue.popleft()
        if revise(domains, xi, xj):
            # if a domain empties out completely, the puzzle is unsolvable
            if len(domains[xi]) == 0:
                return False
            # re-add neighbors since xi's domain just changed
            for xk in neighbors[xi]:
                if xk != xj:
                    queue.append((xk, xi))
    return True

def select_unassigned(assignment, domains):
    # MRV heuristic: find the empty cell with the fewest possible options left
    unassigned = [v for v in domains.keys() if v not in assignment]
    if not unassigned:
        return None
    return min(unassigned, key=lambda var: len(domains[var]))

def forward_check(var, value, domains, neighbors):
    # whenever we assign a value, immediately remove it from all neighbors
    # if a neighbor runs out of options entirely, this path is a dead end
    for neighbor in neighbors[var]:
        if value in domains[neighbor]:
            domains[neighbor].remove(value)
            if len(domains[neighbor]) == 0:
                return False
    return True

def backtrack(assignment, domains, neighbors):
    global calls, failures
    calls += 1

    # if we have 81 cells filled, the board is solved
    if len(assignment) == 81:
        return assignment

    var = select_unassigned(assignment, domains)

    for value in domains[var]:
        assignment[var] = value

        # make a copy so we don't mess up the domains for other branches
        local_domains = copy.deepcopy(domains)
        local_domains[var] = [value]

        # only dig deeper if forward checking doesn't hit a dead end
        if forward_check(var, value, local_domains, neighbors):
            result = backtrack(assignment, local_domains, neighbors)
            if result is not None:
                return result

        # didn't work out, undo the assignment
        del assignment[var]

    failures += 1
    return None

def print_board(assignment):
    for r in range(9):
        row_str = ""
        for c in range(9):
            row_str += str(assignment[(r, c)])
            if c < 8:
                row_str += " "
        print(row_str)

def main():
    global calls, failures
    files = ["easy.txt", "medium.txt", "hard.txt", "veryhard.txt"]
    neighbors = get_neighbors()

    for filename in files:
        calls = 0
        failures = 0
        domains = load_board(filename)

        if domains is None:
            continue

        print("Solving " + filename)

        # narrow down options with ac3 first
        ac3_success = ac3(domains, neighbors)
        if not ac3_success:
            print("No solution exists")
            print("")
            continue

        # grab anything that ac3 already solved for us
        assignment = {}
        for var, d in domains.items():
            if len(d) == 1:
                assignment[var] = d[0]

        solution = backtrack(assignment, domains, neighbors)

        if solution:
            print_board(solution)
        else:
            print("No solution exists")

        print("Backtrack calls: " + str(calls))
        print("Backtrack failures: " + str(failures))
        print("")

if __name__ == "__main__":
    main()