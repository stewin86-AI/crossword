import sys

from crossword import *


class CrosswordCreator():

    def __init__(self, crossword):
        """
        Create new CSP crossword generate.
        """
        self.crossword = crossword
        self.domains = {
            var: self.crossword.words.copy()
            for var in self.crossword.variables
        }

    def letter_grid(self, assignment):
        """
        Return 2D array representing a given assignment.
        """
        letters = [
            [None for _ in range(self.crossword.width)]
            for _ in range(self.crossword.height)
        ]
        for variable, word in assignment.items():
            direction = variable.direction
            for k in range(len(word)):
                i = variable.i + (k if direction == Variable.DOWN else 0)
                j = variable.j + (k if direction == Variable.ACROSS else 0)
                letters[i][j] = word[k]
        return letters

    def print(self, assignment):
        """
        Print crossword assignment to the terminal.
        """
        letters = self.letter_grid(assignment)
        for i in range(self.crossword.height):
            for j in range(self.crossword.width):
                if self.crossword.structure[i][j]:
                    print(letters[i][j] or " ", end="")
                else:
                    print("█", end="")
            print()

    def save(self, assignment, filename):
        """
        Save crossword assignment to an image file.
        """
        from PIL import Image, ImageDraw, ImageFont
        cell_size = 100
        cell_border = 2
        interior_size = cell_size - 2 * cell_border
        letters = self.letter_grid(assignment)
      
        # Create a blank canvas
        img = Image.new(
            "RGBA",
            (self.crossword.width * cell_size,
             self.crossword.height * cell_size),
            "black"
        )
        font = ImageFont.truetype("assets/fonts/OpenSans-Regular.ttf", 80)
        draw = ImageDraw.Draw(img)

        for i in range(self.crossword.height):
            for j in range(self.crossword.width):

                rect = [
                    (j * cell_size + cell_border,
                     i * cell_size + cell_border),
                    ((j + 1) * cell_size - cell_border,
                     (i + 1) * cell_size - cell_border)
                ]
                if self.crossword.structure[i][j]:
                    draw.rectangle(rect, fill="white")
                    if letters[i][j]:
                        _, _, w, h = draw.textbbox((0, 0), letters[i][j], font=font)
                        draw.text(
                            (rect[0][0] + ((interior_size - w) / 2),
                             rect[0][1] + ((interior_size - h) / 2) - 10),
                            letters[i][j], fill="black", font=font
                        )

        img.save(filename)

    def solve(self):
        """
        Enforce node and arc consistency, and then solve the CSP.
        """
        self.enforce_node_consistency()
        self.ac3()
        return self.backtrack(dict())


    def enforce_node_consistency(self):    ###DONE    
        """
        Update `self.domains` such that each variable is node-consistent.
        (Remove any values that are inconsistent with a variable's unary
         constraints; in this case, the length of the word.)
        """
        for chiave in self.domains.keys():
            #print(chiave.i)         
            #print(chiave.j)
            #print(chiave.direction)
            #print(chiave.length)
            #print(chiave.cells)
            #print(self.domains[chiave])
            for value in self.domains[chiave].copy():      #creo una copia con .copy perchè non posso iterare direttamente sul set            
                if chiave.length != len(value):
                    self.domains[chiave].discard(value)                    
        return self.domains


    def revise(self, x, y, i, j):    ###
        """
        Make variable `x` arc consistent with variable `y`.
        To do so, remove values from `self.domains[x]` for which there is no
        possible corresponding value for `y` in `self.domains[y]`.

        Return True if a revision was made to the domain of `x`; return
        False if no revision was made.
        """
        # pseudo code: #check arc-consistency
        """
        def function REVISE(csp, X,Y):
            revised = False
            for x in X.domain:
                if no y in Y.domain satisfies constraint for (X,Y):
                    delete x from X.domain
                    revised = True
                return revised
        """
        revised = False              
        words_to_remove = set()

        for value_x in self.domains[x]:            
            satisfy = any(value_x[i] == value_y[j] for value_y in self.domains[y])
            
            if not satisfy:
                words_to_remove.add(value_x)
                revised = True
                
        if revised:
            self.domains[x] -= words_to_remove            
        return revised


    def ac3(self, arcs=None):    ###
        """
        Update `self.domains` such that each variable is arc consistent.
        If `arcs` is None, begin with initial list of all arcs in the problem.
        Otherwise, use `arcs` as the initial list of arcs to make consistent.

        Return True if arc consistency is enforced and no domains are empty;
        return False if one or more domains end up empty.
        """
        # pseudo code: #AC3 ALGO         
        """
        def AC-3(csp):
            queue = all arcs in csp problem
            while queue not empty:
                (X,Y) = DEQUEUE(queue)
                if Revise(csp, X,Y):
                    if size of X.domain == 0:
                        return False
                    for each Z n X.neighbors - {Y}:
                            ENQUEUE(queue,(Z,X))
            return True
        """ 
        # queue = all arcs in csp problem
        arcs = [
                (v1, v2, indices[0], indices[1]) 
                for (v1, v2), indices in self.crossword.overlaps.items() 
                if indices is not None
                ]
        #print(arcs)

        # while queue not empty:
        while arcs:
            X, Y, i, j = arcs.pop(0)
            # recall revise
            if self.revise(X,Y,i,j):
                if len(self.domains[X]) == 0:
                    return False
                
                for Z in self.crossword.neighbors(X) - {Y}:
                    iz, ix = self.crossword.overlaps[Z, X]
                    arcs.append((Z, X, iz, ix))
        return True


     

    def assignment_complete(self, assignment):
        """
        Return True if `assignment` is complete (i.e., assigns a value to each
        crossword variable); return False otherwise.
        """
        if set(assignment.keys()) == self.crossword.variables and all(assignment.values()):
            return True
        else:
            return False



    def consistent(self, assignment):
        """
        Return True if `assignment` is consistent (i.e., words fit in crossword
        puzzle without conflicting characters); return False otherwise.
        """
        if len(set(assignment.values())) != len(set(assignment.keys())):
            return False
        if any(variable.length != len(word) for variable, word in assignment.items()):
            return False

        for variable, word in assignment.items():
            for neighbor in self.crossword.neighbors(variable).intersection(assignment.keys()):
                overlap = self.crossword.overlaps[variable, neighbor]
                if word[overlap[0]] != assignment[neighbor][overlap[1]]:
                    return False
        return True


    #def maintaining_arc_consistency(self, assignment):
    #    """
    #    Return True if `assignment` is consistent (i.e., words fit in crossword
    #    puzzle without conflicting characters); return False otherwise.
    #    """
    #    raise NotImplementedError

    #    algorthm for enforcing arc-consistency every time we make a new assignment
    #    when we make a new assignment to X, calls AC-3, starting with a queue of all arcs (X,Y) where Y is a neighbor of X


    def order_domain_values(self, var, assignment):   ###
        """
        Return a list of values in the domain of `var`, in order by
        the number of values they rule out for neighboring variables.
        The first value in the list, for example, should be the one
        that rules out the fewest values among the neighbors of `var`.
        """
        # return variables in order by number of choices that are ruled out for neighboring variables
        # try least costraining values first
        num_choices_eliminated = {word: 0 for word in self.domains[var]}
        neighbors = self.crossword.neighbors(var)
        for word_var in self.domains[var]:
            for neighbor in (neighbors - assignment.keys()):
                overlap = self.crossword.overlaps[var, neighbor]
                for word_n in self.domains[neighbor]:
                    if word_var[overlap[0]] != word_n[overlap[1]]:
                        num_choices_eliminated[word_var] += 1
        sorted_list = sorted(num_choices_eliminated.items(), key=lambda x: x[1])
        return [x[0] for x in sorted_list]




    def select_unassigned_variable(self, assignment):   ###
        """
        Return an unassigned variable not already part of `assignment`.
        Choose the variable with the minimum number of remaining values
        in its domain. If there is a tie, choose the variable with the highest
        degree. If there is a tie, any of the tied variables are acceptable
        return values.
        """
        # pseudo code: select_unassigned_variable
        # strategies:
        # (1) MRV: select the Variable that has the smallest Domain
        # (2) select the Variable that has the highest Degree
        #print(self.domains)
        unassigned = [var for var in self.crossword.variables if var not in assignment]        
        # MRV with degree for secondary choice 
        return min(unassigned, key=lambda v: len(self.domains[v]))



    def backtrack(self, assignment):     ###
        """
        Using Backtracking Search, take as input a partial assignment for the
        crossword and return a complete assignment if possible to do so.

        `assignment` is a mapping from variables (keys) to words (values).
        If no assignment is possible, return None.
        """
        # pseudo code: BACKTRACK ALGO
        """
        def BACKTRACK(csp, assignment):
            if assignment complete: 
                return assignment
            var = SELECT-UNASSIGNED-VAR(assignment,csp)
            for value in DOMAIN-VALUES(var,assignment,csp)
                if value CONSISTENT with assignment:
                    add {var=value} to assignment
                    result: BACKTRACK(csp, assignment)  #RECURSION
                    if result != failure: 
                        return result
                remove {var=value} from assignment           
            return failure
        """ 
        if self.assignment_complete(assignment):
            return assignment

        variable = self.select_unassigned_variable(assignment)
        for value in self.order_domain_values(variable, assignment):
            test_assignment = assignment.copy()
            test_assignment[variable] = value
            if self.consistent(test_assignment):
                assignment[variable] = value
                result = self.backtrack(assignment)
                if result is not None:
                    return result
            assignment.pop(variable, None)
        return None



    

    #def backtrack_with_arc_consistency(self, assignment):     not necessary ###
        """
        Using Backtracking Search, take as input a partial assignment for the
        crossword and return a complete assignment if possible to do so.

        `assignment` is a mapping from variables (keys) to words (values).

        If no assignment is possible, return None.
        """
        # pseudo code: BACKTRACK ALGO
        """
        def BACKTRACK(csp, assignment):
            if assignment complete: 
                return assignment
            var = SELECT-UNASSIGNED-VAR(assignment,csp)
            for value in DOMAIN-VALUES(var,assignment,csp)
                if value consistent with assignment:
                    add {var=value} to assignment
                    inferences = INFERENCE(assignment,csp)
                    if inferences != failure: add inferences to assignment
                    result: BACKTRACK(csp, assignment)  #RECURSION
                    if result != failure: 
                        return result
                remove {var=value} and inferences from assignment           
            return failure
        """  
    #raise NotImplementedError



def main():

    # Check usage
    if len(sys.argv) not in [3, 4]:
        sys.exit("Usage: python generate.py structure words [output]")

    # Parse command-line arguments
    structure = sys.argv[1]
    words = sys.argv[2]
    output = sys.argv[3] if len(sys.argv) == 4 else None

    # Generate crossword
    crossword = Crossword(structure, words)
    creator = CrosswordCreator(crossword)
    assignment = creator.solve()

    # Print result
    if assignment is None:
        print("No solution.")
    else:
        creator.print(assignment)
        if output:
            creator.save(assignment, output)


if __name__ == "__main__":
    main()
