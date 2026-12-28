import java.io.*;
import java.util.*;

public class Main {
    static String longestPalindrome(String s) {
        //@ start
        int n = s.length();
        int bestStart = 0, bestLength = 0;
        //@ centre
        for (int centre = 0; centre < 2 * n - 1; centre++) {
            int left = centre / 2;
            int right = left + centre % 2;
            //@ grow
            while (left >= 0 && right < n && s.charAt(left) == s.charAt(right)) {
                left--;
                right++;
            }
            //@ keep
            int length = right - left - 1;
            if (length > bestLength) {
                bestLength = length;
                bestStart = left + 1;
            }
        //@ -
        }
        //@ done
        return s.substring(bestStart, bestStart + bestLength);
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        System.out.println(longestPalindrome(in.readLine().trim()));
    //@ -
    }
}
