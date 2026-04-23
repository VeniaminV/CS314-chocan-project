class Node:
    def __init__(self, data):
        self.data = data
        self.next = None


class LinkedList:
    def __init__(self):
        self.head = None

    def is_empty(self):
        return self.head is None


    def insert_sorted(self, data):
        new_node = Node(data)

        # Case 1: empty OR insert at front
        if (self.head is None or
            data.get_name().lower() < self.head.data.get_name().lower()):
            new_node.next = self.head
            self.head = new_node
            return

        current = self.head

        while (current.next is not None and
               current.next.data.get_name().lower() < data.get_name().lower()):
            current = current.next

        new_node.next = current.next
        current.next = new_node

        
    def display_all(self):
        if self.head is None:
            print("List is empty.")
            return

        current = self.head
        while current is not None:
            current.data.display()
            print()
            current = current.next