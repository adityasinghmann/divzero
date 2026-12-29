import java.io.*;
import java.util.*;

public class Main {
    static String shortest(String s, String t) {
        //@ start
        int[] need = new int[128];
        for (char c : t.toCharArray()) need[c]++;
        int missing = t.length();
        int left = 0, from = 0, best = s.length() + 1;
        for (int right = 0; right < s.length(); right++) {
            //@ enter
            if (need[s.charAt(right)] > 0) missing--;
            need[s.charAt(right)]--;
            while (missing == 0) {
                //@ record
                if (right - left + 1 < best) {
                    best = right - left + 1;
                    from = left;
                }
                //@ shrink
                need[s.charAt(left)]++;
                if (need[s.charAt(left)] > 0) missing++;
                left++;
            //@ -
            }
        }
        //@ done
        return best > s.length() ? "-1" : s.substring(from, from + best);
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        System.out.println(shortest(in.readLine().trim(), in.readLine().trim()));
    //@ -
    }
}
