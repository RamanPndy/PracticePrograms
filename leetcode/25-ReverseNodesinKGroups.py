# Definition for singly-linked list.
class ListNode(object):
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next
class Solution(object):
    def reverseKGroup(self, head, k):
        """
        :type head: Optional[ListNode]
        :type k: int
        :rtype: Optional[ListNode]
        Problem: Given a linked list, reverse the nodes of a linked list k at a time and return its modified list.
        Input: head = [1,2,3,4,5], k = 2
        Output: [2,1,4,3,5]
        Explanation: The linked list is reversed in groups of k nodes. 
        If the number of nodes is not a multiple of k then left-out nodes in the end should remain as it is.
        Approach:
        - Use a dummy node to simplify edge cases and maintain a pointer to the previous group's end.
        - Count the total number of nodes in the linked list.
        - While there are at least k nodes remaining, reverse the next k nodes:
            - Identify the start and end of the current group.
            - Reverse the nodes in the current group.
            - Connect the previous group's end to the new head of the reversed group.
            - Move the previous group's end pointer to the end of the reversed group.
        - Return the next of the dummy node, which points to the new head of the modified list.
        Why this Approach?
        This approach is efficient because it processes the linked list in a single pass, 
        reversing nodes in groups of k while maintaining the connections between the groups. 
        By using a dummy node and a pointer to the previous group's end, we can easily manage the connections 
        without needing additional data structures or complex logic.
        What is previous group and current group?
        The previous group refers to the last group of k nodes that was processed and reversed.
        The current group refers to the next group of k nodes that is about to be processed and reversed. 
        By maintaining a pointer to the end of the previous group, we can easily connect it to the 
        new head of the reversed current group, ensuring that the linked list remains properly connected after.
        Time complexity: O(n), where n is the number of nodes in the linked list, as we traverse the list once.
        Space complexity: O(1), as we are using a constant amount of extra space for pointers and variables.
        Steps:
        1. Define a helper function to reverse a linked list segment of length k.
        2. Count the total number of nodes in the linked list.
        3. Initialize a dummy node and set its next to the head of the list.
        4. Maintain a pointer to the previous group's end, starting with the dummy node.
        5. While there are at least k nodes remaining:
            a. Identify the start and end of the current group.
            b. Reverse the nodes in the current group using the helper function.
            c. Connect the previous group's end to the new head of the reversed group.
            d. Move the previous group's end pointer to the end of the reversed group.
            e. Decrease the count of remaining nodes by k.
        6. Return the next of the dummy node, which points to the new head of the modified list.
        """
        # Helper function to reverse a linked list segment
        def reverseLinkedList(head, k):
            prev = None
            current = head
            while k:
                next_node = current.next
                current.next = prev
                prev = current
                current = next_node
                k -= 1
            return prev

        # Count the number of nodes in the linked list
        count = 0
        current = head
        while current:
            count += 1
            current = current.next

        dummy = ListNode(0)
        dummy.next = head
        prev_group_end = dummy

        while count >= k:
            group_start = prev_group_end.next
            group_end = group_start

            # Move group_end to the end of the current group
            for _ in range(k - 1):
                group_end = group_end.next

            next_group_start = group_end.next

            # Reverse the current group
            reversed_head = reverseLinkedList(group_start, k)

            # Connect the previous group with the reversed group
            prev_group_end.next = reversed_head
            group_start.next = next_group_start

            # Move prev_group_end to the end of the reversed group
            prev_group_end = group_start

            count -= k

        return dummy.next
        