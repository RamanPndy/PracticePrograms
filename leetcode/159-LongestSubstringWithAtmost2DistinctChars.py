class Solution(object):
    def lengthOfLongestSubstringTwoDistinct(self, s):
        """
        :type s: str
        :rtype: int
        Input: s = "eceba"
        Output: 3
        Explanation: The substring is "ece" which its length is 3.
        Approach:
        - Use a sliding window approach with two pointers to track the longest substring 
            with at most two distinct characters.
        - Use a dictionary to count the occurrences of characters in the current window.
        - Expand the right pointer to include new characters and update the character count.
        - If the number of distinct characters exceeds two, shrink the window from the left 
            until there are at most two distinct characters.
        - Keep track of the maximum length of valid substrings found during this process.
        Why Sliding Window?
        The sliding window technique allows us to efficiently find the longest substring by 
        maintaining a dynamic range of characters and adjusting it based on the constraints 
        (at most two distinct characters).
        Steps:
        1. Initialize left and right pointers, a character count dictionary, and a variable for max length.
        2. Expand the right pointer and update character counts.
        3. If distinct character count exceeds two, shrink from the left until valid.
        4. Update max length after each valid expansion.
        5. Return max length after processing the entire string.
        Time Complexity: O(n), where n is the length of the string, as each character is processed at most twice 
        (once when added and once when removed).
        Space Complexity: O(1), as the character count dictionary will hold at most three distinct characters 
        (two distinct characters and one for the character being removed).
        """
        left = 0
        char_count = {}
        max_length = 0

        for right in range(len(s)):
            char_count[s[right]] = char_count.get(s[right], 0) + 1

            while len(char_count) > 2:
                char_count[s[left]] -= 1 # Decrease the count of the character at the left pointer
                if char_count[s[left]] == 0:
                    del char_count[s[left]]
                left += 1

            max_length = max(max_length, right - left + 1)

        return max_length