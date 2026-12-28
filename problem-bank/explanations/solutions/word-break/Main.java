import java.io.*;
import java.util.*;

public class Main {
    static boolean canCut(String s, String[] dictionary) {
        //@ start
        int n = s.length();
        boolean[] can = new boolean[n + 1];
        can[0] = true;
        //@ loop
        for (int i = 1; i <= n; i++) {
            //@ word
            for (String word : dictionary) {
                int start = i - word.length();
                //@ check
                if (start >= 0 && can[start]
                    && s.startsWith(word, start)) {
                    can[i] = true;
                    break;
                }
            //@ -
            }
        }
        //@ done
        return can[n];
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        String s = in.readLine().trim();
        String[] dictionary = new String[Integer.parseInt(in.readLine().trim())];
        for (int i = 0; i < dictionary.length; i++) {
            dictionary[i] = in.readLine().trim();
        }
        System.out.println(canCut(s, dictionary));
    //@ -
    }
}
