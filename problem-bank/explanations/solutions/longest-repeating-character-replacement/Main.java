import java.io.*;
import java.util.*;

public class Main {
    static int longest(String s, int k) {
        //@ start
        int[] count = new int[26];
        int left = 0, best = 0;
        for (int right = 0; right < s.length(); right++) {
            //@ enter
            count[s.charAt(right) - 'A']++;
            while (right - left + 1 - Arrays.stream(count).max().getAsInt() > k) {
                //@ shrink
                count[s.charAt(left) - 'A']--;
                left++;
            //@ -
            }
            //@ record
            best = Math.max(best, right - left + 1);
        //@ -
        }
        //@ done
        return best;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        String s = in.readLine().trim();
        int k = Integer.parseInt(in.readLine().trim());
        System.out.println(longest(s, k));
    //@ -
    }
}
