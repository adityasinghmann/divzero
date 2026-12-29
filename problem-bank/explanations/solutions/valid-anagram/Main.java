import java.io.*;
import java.util.*;

public class Main {
    static boolean anagrams(String s, String t) {
        //@ length
        if (s.length() != t.length()) return false;
        //@ up
        int[] count = new int[26];
        for (char c : s.toCharArray()) count[c - 'a']++;
        //@ down
        for (char c : t.toCharArray()) {
            count[c - 'a']--;
            if (count[c - 'a'] < 0) return false;
        }
        //@ done
        return true;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        String s = in.readLine().trim(), t = in.readLine().trim();
        System.out.println(anagrams(s, t));
    //@ -
    }
}
